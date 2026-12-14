"""Adversarial witness for PR #2930 head 219fef8bf974aa302ea19fe52ec74fa973d7d9dc (Ruling 9 V1).

Proves four deterministic blocking defects in road/approval_status.py on both Python 3.14 and Python 3.12:
1. Uncaught KeyError crash on backslash-escaped multi-backtick runs (`\\`` / `\\```) in _render_paragraph.
2. CommonMark 0.31.2 §6.3 / §4.7 link blinding & smuggling (nested link deactivation, title-only inline
   link, quote-prefixed bare link destination, container-nested ref defs, phantom code-span ref def).
3. CommonMark 0.31.2 §4.2 / §4.4 / §4.6 / §5 block-structure blinding (HTML blocks with ```, list-item
   code fences & comments, indented code blocks, ATX headings, blockquote continuation, HTML5 PI/CDATA
   bogus-comment breakout).
4. CommonMark 0.31.2 §2.2 bare-CR (\\r) line-ending smuggling and numeric HTML entity smuggling of
   non-portable Unicode 16.0 outlined Latin (`_ASSIGNED_AFTER_15`) bypassing the raw-text guard.

Standard library only; runs on Python 3.12 and Python 3.14.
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


def _record(body="1. Fictional approval note.\n", **overrides):
    fields = {
        "header": "APPROVAL: GRANTED",
        "commit": SHA,
        "approved_by": "Approver Session (Model B)",
        "made_by": "Maker Session",
        "attacked_by": "Reviewer Session",
        "orchestrated_by": "Orchestrator Session",
        "integration": f"main {MAIN_SHA} with head {SHA}, tree {TREE_SHA}",
    }
    fields.update(overrides)
    return (
        f"{fields['header']}\n"
        f"Commit approved: {fields['commit']}\n"
        f"Approved by: {fields['approved_by']}\n"
        f"Made by: {fields['made_by']}\n"
        f"Attacked by: {fields['attacked_by']}\n"
        f"Orchestrated by: {fields['orchestrated_by']}\n"
        f"Integration: {fields['integration']}\n\n"
        f"{body}"
    )


def _run_apply(record_text):
    with tempfile.TemporaryDirectory() as tmp:
        rec = os.path.join(tmp, "rec.md")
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
        return code, called, err.getvalue()


class ApprovalStatusAttack2930V1(unittest.TestCase):
    def test_negative_controls_pass_cleanly(self):
        """Control: valid records with legitimate CommonMark constructs pass with exit 0 and one status call."""
        controls = {
            "plain_record": _record(),
            "double_backslash_backticks": _record("1. Escaped backslash before code: \\\\``x``.\n"),
            "legitimate_links_and_blocks": _record(
                "1. Checked [PR #2930](https://example.com) and [doc][r].\n\n"
                "> [r]: https://example.com/doc\n\n"
                "<div>\n```\nordinary code\n```\n</div>\n\n"
                "    indented code line\n\n"
                "# Heading note\n"
                "All checks green with entity &#65;.\n"
            ),
            "crlf_record": _record().replace("\n", "\r\n"),
        }
        for label, rec in controls.items():
            with self.subTest(control=label):
                code, called, err = _run_apply(rec)
                self.assertEqual((code, len(called)), (0, 1), f"{label}: {err}")

    def test_finding1_escaped_multi_backticks_do_not_crash_keyerror(self):
        """F1: Backslash-escaped multi-backtick runs must not crash _render_paragraph with uncaught KeyError."""
        for label, rec in {
            "escaped_double_backtick_body": _record("1. Note about \\`` escaping.\n"),
            "escaped_triple_backtick_body": _record("1. Note about \\``` escaping.\n"),
            "escaped_double_backtick_approved_by": _record(approved_by="Approver \\`` Session (Model B)"),
        }.items():
            with self.subTest(valid_escape=label):
                code, called, err = _run_apply(rec)
                self.assertEqual((code, len(called)), (0, 1), f"{label}: {err}")

        code, called, err = _run_apply(_record("1. \\`` APPROVAL: REFUSED\n"))
        self.assertEqual((code, called), (2, []), f"invalid escaped-backtick record must refuse with exit 2: {err}")

    def test_finding2_commonmark_link_blinding_and_smuggling_are_refused(self):
        """F2: CommonMark §6.3 / §4.7 link blinding and smuggling must never accept a second visible APPROVAL:."""
        vectors = {
            "nested_link_multiline_title_blinding": '[[x](https://a)](https://b "x\n<b>APPROVAL</b>: REFUSED\n")\n',
            "nested_link_singleline_title_blinding": '[[x](https://a)](https://b "<b>APPROVAL</b>: REFUSED")\n',
            "title_only_dquote_blinding": '[x]("a b\n<b>APPROVAL</b>: REFUSED\n")\n',
            "title_only_squote_blinding": "[x]('a b\n<b>APPROVAL</b>: REFUSED\n')\n",
            "bare_dest_dquote_smuggling": '[APPROVAL]("a): REFUSED\n',
            "bare_dest_squote_smuggling": "[APPROVAL]('a): REFUSED\n",
            "refdef_in_blockquote": "[APPROVAL][r]: REFUSED\n\n> [r]: https://example.com\n",
            "refdef_in_bullet_list": "[APPROVAL][r]: REFUSED\n\n- [r]: https://example.com\n",
            "refdef_in_ordered_list": "[APPROVAL][r]: REFUSED\n\n1. [r]: https://example.com\n",
            "phantom_refdef_in_codespan": (
                "`foo\n[<b>APPROVAL</b>: REFUSED]: https://example.com\n`\n\n"
                "[x][<b>APPROVAL</b>: REFUSED]\n"
            ),
        }
        for label, body in vectors.items():
            with self.subTest(link_vector=label):
                code, called, err = _run_apply(_record("1. Fictional note.\n\n" + body))
                self.assertEqual((code, called), (2, []), f"{label} bypassed guard (err={err!r})")

    def test_finding3_commonmark_block_structure_and_html5_blinding_are_refused(self):
        """F3: CommonMark §4.2/§4.4/§4.6/§5 block-structure and HTML5 PI/CDATA blinding must be refused."""
        vectors = {
            "html_block_div_fake_fence": "<div>\n```\n<b>APPROVAL</b>: REFUSED\n```\n</div>\n",
            "html_block_span_type7_fake_fence": "<span>\n```\n<b>APPROVAL</b>: REFUSED\n</span>\n",
            "html_block_pre_type1_fake_fence": "<pre>\n```\n<b>APPROVAL</b>: REFUSED\n</pre>\n",
            "list_fence_closer_opens_fake_fence": "- ```\n  x\n  ```\n<b>APPROVAL</b>: REFUSED\n",
            "list_fence_contains_comment_opener": "- ```\n  <!--\n  ```\n\n<b>APPROVAL</b>: REFUSED\n\n-->\n",
            "indented_code_4sp_comment_blinding": "    <!--\n<b>APPROVAL</b>: REFUSED\n    -->\n",
            "indented_code_tab_comment_blinding": "\t<!--\n<b>APPROVAL</b>: REFUSED\n\t-->\n",
            "indented_code_tag_attr_blinding": '    <a title="\n<b>APPROVAL</b>: REFUSED\n    ">\n',
            "indented_code_backtick_blinding": "    `\n<b>APPROVAL</b>: REFUSED\n    `\n",
            "atx_heading_comment_blinding": "# <!--\n<b>APPROVAL</b>: REFUSED\n-->\n",
            "atx_heading_backtick_blinding": "# `\n<b>APPROVAL</b>: REFUSED\n`\n",
            "blockquote_split_colon": "> APPROVAL\n> : REFUSED\n",
            "html5_pi_bogus_comment_breakout": "<? > <b>APPROVAL</b>: REFUSED ?>\n",
            "html5_cdata_bogus_comment_breakout": "<![CDATA[ > <b>APPROVAL</b>: REFUSED ]]>\n",
        }
        for label, body in vectors.items():
            with self.subTest(block_vector=label):
                code, called, err = _run_apply(_record("1. Fictional note.\n\n" + body))
                self.assertEqual((code, called), (2, []), f"{label} bypassed guard (err={err!r})")

    def test_finding4_bare_cr_and_entity_encoded_nonportable_unicode_are_refused(self):
        """F4: Bare CR (§2.2) line endings and numeric HTML entities decoding non-portable Unicode must be refused."""
        vectors = {
            "bare_cr_html_open_tag": "APPRO<b\r>VAL</b>: REFUSED\n",
            "bare_cr_html_close_tag": "<b>APPROVAL</b\r>: REFUSED\n",
            "bare_cr_inline_link": "[APPROVAL](\rhttps://example.com): REFUSED\n",
            "bare_cr_refdef": "[APPROVAL][r]: REFUSED\r\r[r]: https://example.com\n",
            "entity_outlined_full_approval": (
                "&#x1ccd6;&#x1cce5;&#x1cce5;&#x1cce7;&#x1cce4;&#x1cceb;&#x1ccd6;&#x1cce1;: REFUSED\n"
            ),
            "entity_outlined_partial_approval": "&#x1ccd6;PPROVAL: REFUSED\n",
        }
        for label, body in vectors.items():
            with self.subTest(norm_vector=label):
                code, called, err = _run_apply(_record("1. Fictional note.\n\n" + body))
                self.assertEqual((code, called), (2, []), f"{label} bypassed guard (err={err!r})")


if __name__ == "__main__":
    unittest.main()
