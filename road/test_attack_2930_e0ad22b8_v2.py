"""Adversarial witness for PR #2930 (e0ad22b8bc7098b6194f88aef88570896b801217) on road/approval_status.py.

Two blocking defects in the CommonMark/HTML global `APPROVAL:` guard (road/approval_status.py:72-89, 191-200):

1. Input-controlled blinding of the `rendered` guard: `html.unescape(text_lf)` runs before `_strip_html_comments`
   and `_HTML_TAG.sub`, and both strippers ignore Markdown code spans and CommonMark tag grammar. Code-span
   `` `<!--` ``..`` `-->` ``, escaped `` &lt;!-- ``..`` --&gt; ``, escaped `` &lt;b ... &gt; ``, or non-HTML prose
   `` <y 1 ... > `` erases visible body lines like `` APPROVAL&#58; REFUSED ``, `` <b>APPROVAL</b>: REFUSED ``, or
   `` [APPROVAL](https://example.com): REFUSED `` from `rendered_folded`, admitting a second visible `APPROVAL:` line.
2. Standard CommonMark syntax bypasses `_MD_LINK`, `_HTML_TAG`, and `_strip_html_comments` directly: reference links
   (`[APPROVAL][ref]:`, `[APPROVAL][]:`, `See [APPROVAL]:`), balanced-parenthesis/titled/multi-line inline links
   (`[APPROVAL](https://en.wikipedia.org/wiki/Foo_(bar)):`), multi-line or quoted-`<` HTML tags
   (`<b>APPROVAL</b\\n>:`, `APPRO<span title="a<b">VAL</span>:`), and CommonMark 0.30+ shortest HTML comments
   (`APPRO<!-->VAL:`, `APPRO<!--->VAL:`).

Standard library only; no network; runs on Python 3.12 and Python 3.14:
    python3 -E -s -B -m unittest road.test_attack_2930_e0ad22b8_v2
    python3 -I -B road/test_attack_2930_e0ad22b8_v2.py
"""
import contextlib
import io
import os
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

import approval_status  # noqa: E402

SHA = "a" * 40
MAIN_SHA = "b" * 40
TREE_SHA = "c" * 40


def _base_record(body="1. Fictional approval note.\n"):
    return (
        "APPROVAL: GRANTED\n"
        f"Commit approved: {SHA}\n"
        "Approved by: Approver Session (Model B)\n"
        "Made by: Maker Session\n"
        "Attacked by: Reviewer Session\n"
        "Orchestrated by: Orchestrator Session\n"
        f"Integration: main {MAIN_SHA} with head {SHA}, tree {TREE_SHA}\n\n"
        f"{body}"
    )


def _run_apply(record_text):
    with tempfile.TemporaryDirectory() as tmp:
        rec = os.path.join(tmp, "record.md")
        with open(rec, "w", encoding="utf-8", newline="") as fh:
            fh.write(record_text)
        called = []

        def fake_run(call):
            called.append(call)
            return subprocess.CompletedProcess(call, 0)

        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = approval_status.main(
                ["--repo", "librationhq/platform", "--commit", SHA, "--record", rec, "--apply"],
                run=fake_run,
                who=("", True),
            )
        return code, called, out.getvalue(), err.getvalue()


class ApprovalStatusCommonMarkWitnessTests(unittest.TestCase):
    def test_negative_controls_accept_legitimate_markdown_records(self):
        legit_bodies = {
            "plain note": "1. Verified gates and road/approval_status.py cleanly.\n",
            "legitimate markdown link and math": (
                "Reviewed [PR #2930](https://en.wikipedia.org/wiki/Foo_(bar)) with a < b and c > d.\n"
                "Reference [spec][1] checked.\n\n[1]: https://example.com\n"
            ),
            "legitimate html comment without approval": "<!-- internal review note -->\n1. All gates checked.\n",
            "legitimate code spans of comment markers": "Checked literal `<!--` and `-->` handling cleanly.\n",
        }
        for label, body in legit_bodies.items():
            with self.subTest(control=label):
                code, called, _out, err = _run_apply(_base_record(body))
                self.assertEqual(code, 0, f"legitimate record rejected ({label}): {err}")
                self.assertEqual(len(called), 1, f"expected single status write for {label}")

    def test_finding_1_input_cannot_blind_rendered_guard_to_admit_second_visible_approval(self):
        blinding_bodies = {
            "code-span comment blinds HTML entity APPROVAL": (
                "`<!--`\nAPPROVAL&#58; REFUSED\n`-->`\n"
            ),
            "code-span comment blinds HTML bold APPROVAL": (
                "`<!--`\n<b>APPROVAL</b>: REFUSED\n`-->`\n"
            ),
            "code-span comment blinds Markdown link APPROVAL": (
                "`<!--`\n[APPROVAL](https://example.com): REFUSED\n`-->`\n"
            ),
            "escaped HTML comment blinds HTML entity APPROVAL": (
                "&lt;!--\nAPPROVAL&#58; REFUSED\n--&gt;\n"
            ),
            "escaped HTML comment blinds HTML bold APPROVAL": (
                "&lt;!--\n<b>APPROVAL</b>: REFUSED\n--&gt;\n"
            ),
            "escaped angle brackets swallow HTML entity APPROVAL": (
                "Check a &lt;b and APPROVAL&#58; REFUSED &gt; c\n"
            ),
            "non-HTML prose angle brackets swallow HTML entity APPROVAL": (
                "Check x <y 1 APPROVAL&#58; REFUSED > z\n"
            ),
            "shortest HTML comment opener swallows following HTML entity APPROVAL": (
                "<!-->\nAPPROVAL&#58; REFUSED\n<!-- note -->\n"
            ),
        }
        bypassed = []
        for label, body in blinding_bodies.items():
            code, called, _out, _err = _run_apply(_base_record(body))
            if code != 2 or called:
                bypassed.append(f"{label}: exit={code}, writes={len(called)}")
        self.assertEqual(
            bypassed,
            [],
            "rendered guard blinded to admit a second visible `APPROVAL:`:\n  " + "\n  ".join(bypassed),
        )

    def test_finding_2_standard_commonmark_links_html_tags_and_short_comments_cannot_smuggle_approval(self):
        smuggling_bodies = {
            "CommonMark full reference link": (
                "[APPROVAL][ref]: REFUSED\n\n[ref]: https://example.com\n"
            ),
            "CommonMark collapsed reference link": (
                "[APPROVAL][]: REFUSED\n\n[APPROVAL]: https://example.com\n"
            ),
            "CommonMark shortcut reference link": (
                "See [APPROVAL]: REFUSED\n\n[APPROVAL]: https://example.com\n"
            ),
            "CommonMark inline link with balanced parens in URL": (
                "[APPROVAL](https://en.wikipedia.org/wiki/Foo_(bar)): REFUSED\n"
            ),
            "CommonMark inline link with parens in title": (
                '[APPROVAL](https://example.com "note (1)"): REFUSED\n'
            ),
            "CommonMark inline link spanning newline": (
                "[APPROVAL](\nhttps://example.com): REFUSED\n"
            ),
            "CommonMark closing HTML tag with newline before >": (
                "<b>APPROVAL</b\n>: REFUSED\n"
            ),
            "CommonMark opening HTML tag with newline before >": (
                "APPRO<b\n>VAL</b>: REFUSED\n"
            ),
            "CommonMark HTML tag with quoted < in attribute": (
                'APPRO<span title="a<b">VAL</span>: REFUSED\n'
            ),
            "CommonMark shortest HTML comment <!-->": (
                "APPRO<!-->VAL: REFUSED\n"
            ),
            "CommonMark shortest HTML comment <!--->": (
                "APPRO<!--->VAL: REFUSED\n"
            ),
        }
        bypassed = []
        for label, body in smuggling_bodies.items():
            code, called, _out, _err = _run_apply(_base_record(body))
            if code != 2 or called:
                bypassed.append(f"{label}: exit={code}, writes={len(called)}")
        self.assertEqual(
            bypassed,
            [],
            "standard CommonMark syntax bypassed `APPROVAL:` guard:\n  " + "\n  ".join(bypassed),
        )


if __name__ == "__main__":
    unittest.main()
