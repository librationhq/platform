"""Adversarial attack witness for PR #3257 @ ebd4f1da (V1, strictly comment-blind).

Demonstrates a deterministic CommonMark 0.31.2 §6.1 / GFM block-boundary code-span
parity-flip bypass in `road/approval_status.py` (`_unwrap_code_spans`, lines 151-217,
and its document-wide invocation in `read_record`, lines 469-470, 487-497, 538-547):

In CommonMark 0.31.2 §6.1 and GitHub Flavored Markdown (`cmark-gfm`), code spans are
inline constructs that NEVER cross block boundaries (blank-line paragraph breaks,
including mandatory blank line 8 after header line 7 `Integration:`, ATX/setext
headings, thematic breaks, indented code blocks, blockquote interruptions/blank lines,
list item boundaries, or GFM table pipe/row boundaries). Because `_unwrap_code_spans`
matches backtick runs across the entire document as one flat string, a single unclosed
backtick run (` or ``) in any earlier block pairs with the opening backtick run of a
later space-padded code span (`APPRO` V `AL: REFUSED`, `Ma` d `e by: Fake Maker`, etc.)
across all four unwrapped views, leaving the inner spaces intact and collapsing blank
lines onto the prior line — so `read_record()` accepts the record as `GRANTED` and the
CLI exits 0 emitting `state=success` while GitHub renders a clean second
`APPROVAL: REFUSED` (including at column 0) or any of the six duplicate tool headers.

Strictly fictional names and data; standard library only; runs on Python 3.12 and 3.14.
"""
import os
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.append(HERE)

import approval_status  # noqa: E402

SHA = "a" * 40
MAIN_SHA = "b" * 40
TREE_SHA = "c" * 40
OTHER_SHA = "1" * 40


def _sample_record(**overrides):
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
        "1. Fictional approval note.\n"
    )


def _run_cli(text, *, repo="o/r", commit=SHA):
    script = os.path.abspath(approval_status.__file__)
    with tempfile.TemporaryDirectory() as td:
        rec = os.path.join(td, "record.md")
        with open(rec, "w", encoding="utf-8", newline="") as fh:
            fh.write(text)
        return subprocess.run(
            [
                sys.executable,
                "-I",
                "-B",
                script,
                "--repo",
                repo,
                "--commit",
                commit,
                "--record",
                rec,
            ],
            capture_output=True,
            text=True,
        )


class AttackPR3257CrossBlockCodeSpanParityTests(unittest.TestCase):
    def _assert_refused(self, payload, *, check_cli=False):
        with self.assertRaises(ValueError):
            approval_status.read_record(payload, SHA)
        if check_cli:
            res = _run_cli(payload)
            self.assertEqual(res.returncode, 2, res.stdout + res.stderr)
            self.assertNotIn("gh api", res.stdout)
            self.assertTrue(res.stderr.startswith("approval_status.py: "), res.stderr)

    def test_positive_and_negative_controls_pass(self):
        # Positive controls: benign space-padded code spans, clean links, and legacy line-3 backtick pass.
        benign = (
            _sample_record()
            + "2. Ran ` python3 -I -B road/test_checks.py ` and `` git merge-tree `` cleanly.\n"
            + "> 3. Quoted ` check_pins.py ` and [verdict](https://example.edu/ok).\n"
        )
        self.assertEqual(approval_status.read_record(benign, SHA), ("GRANTED", "Approver Session"))
        ok_cli = _run_cli(benign)
        self.assertEqual(ok_cli.returncode, 0, ok_cli.stderr)
        self.assertIn("state=success", ok_cli.stdout)

        legacy_esc = _sample_record(approved_by="A\x1b[0m|`xxx")
        self.assertEqual(
            approval_status.read_record(legacy_esc, SHA),
            ("GRANTED", "A\\x1b[0m\\x7c\\x60xxx"),
        )

        # Negative controls: same-paragraph space-padded code spans without prior stray backtick are already refused.
        base = _sample_record()
        for label, payload in (
            ("same_para_approval", base + "2. Verdict: APPRO` V `AL: REFUSED\n"),
            ("same_para_made_by", base + "2. Note: Ma` d `e by: Fake Maker\n"),
        ):
            with self.subTest(neg_control=label):
                self._assert_refused(payload, check_cli=True)

    def test_cross_paragraph_and_even_backtick_parity_flip_refuses_second_approval(self):
        base = _sample_record()
        cases = {
            "para_break_1bt_midline": (
                base + "2. Stray tick `\n\n3. Verdict: APPRO` V `AL: REFUSED\n"
            ),
            "para_break_1bt_col0": (
                base + "2. Stray tick `\n\nAPPRO` V `AL: REFUSED\n"
            ),
            "para_break_even_4bt_midline": (
                base
                + "2. First stray tick `\n\n"
                + "3. Verdict: APPRO` V `AL: REFUSED\n\n"
                + "4. Closing stray tick `\n"
            ),
            "para_break_even_4bt_col0": (
                base
                + "2. First stray tick `\n\n"
                + "APPRO` V `AL: REFUSED\n\n"
                + "4. Closing stray tick `\n"
            ),
            "para_break_2bt_midline": (
                base + "2. Stray ticks ``\n\n3. Verdict: APPRO`` V ``AL: REFUSED\n"
            ),
            "para_break_even_2bt_midline": (
                base
                + "2. First stray ticks ``\n\n"
                + "3. Verdict: APPRO`` V ``AL: REFUSED\n\n"
                + "4. Closing stray ticks ``\n"
            ),
            "para_break_multiline_codespan": (
                base + "2. Stray tick `\n\n3. Verdict: APPRO`\nV\n`AL: REFUSED\n"
            ),
            "para_break_blockquote_multiline": (
                base + "2. Stray tick `\n\n> 3. Verdict: APPRO`\n> V\n> `AL: REFUSED\n"
            ),
            "para_break_list_multiline": (
                base + "2. Stray tick `\n\n2. Verdict: APPRO`\n   V\n   `AL: REFUSED\n"
            ),
            "para_break_emphasis_combo": (
                base + "2. Stray tick `\n\n3. Verdict: *APPRO*` V `*AL:* REFUSED\n"
            ),
            "para_break_link_combo": (
                base + "2. Stray tick `\n\n3. Verdict: [APPRO](https://example.edu)` V `AL: REFUSED\n"
            ),
        }
        cli_keys = {
            "para_break_1bt_midline",
            "para_break_1bt_col0",
            "para_break_even_4bt_midline",
            "para_break_2bt_midline",
        }
        for label, payload in cases.items():
            with self.subTest(case=label):
                self._assert_refused(payload, check_cli=(label in cli_keys))

    def test_header_line7_lone_backtick_cannot_cross_blank_line8_to_blind_body(self):
        hdr7_tick = _sample_record(
            integration=f"main {MAIN_SHA} with head {SHA}, tree {TREE_SHA} `"
        )
        cases = {
            "hdr7_tick_line9_col0_approval": hdr7_tick.replace(
                "1. Fictional approval note.\n",
                "APPRO` V `AL: REFUSED\n",
            ),
            "hdr7_tick_line10_midline_approval": hdr7_tick + "2. Verdict: APPRO` V `AL: REFUSED\n",
            "hdr7_tick_line9_col0_made_by": hdr7_tick.replace(
                "1. Fictional approval note.\n",
                "Ma` d `e by: Fake Maker\n",
            ),
            "hdr7_tick_line10_midline_made_by": hdr7_tick + "2. Note: Ma` d `e by: Fake Maker\n",
        }
        for label, payload in cases.items():
            with self.subTest(case=label):
                self._assert_refused(payload, check_cli=True)

    def test_all_commonmark_and_gfm_block_boundaries_refuse_codespan_parity_flip(self):
        base = _sample_record()
        cases = {
            "atx_heading_midline": base + "# Section `\nVerdict: APPRO` V `AL: REFUSED\n",
            "atx_heading_col0": base + "# Section `\nAPPRO` V `AL: REFUSED\n",
            "setext_heading_dash": base + "Heading `\n---\nVerdict: APPRO` V `AL: REFUSED\n",
            "setext_heading_eq": base + "Heading `\n===\nVerdict: APPRO` V `AL: REFUSED\n",
            "thematic_break": base + "Note `\n\n***\n\nVerdict: APPRO` V `AL: REFUSED\n",
            "indented_code_4sp": base + "\n    `\n\nVerdict: APPRO` V `AL: REFUSED\n",
            "indented_code_tab": base + "\n\t`\n\nVerdict: APPRO` V `AL: REFUSED\n",
            "blockquote_interruption": base + "Note `\n> Verdict: APPRO` V `AL: REFUSED\n",
            "blockquote_blank_line_1bt": base + "> Note `\n>\n> Verdict: APPRO` V `AL: REFUSED\n",
            "blockquote_blank_line_2bt": base + "> Note ``\n>\n> Verdict: APPRO`` V ``AL: REFUSED\n",
            "unordered_list_item": base + "- item one `\n- Verdict: APPRO` V `AL: REFUSED\n",
            "unordered_list_col0": base + "- item one `\n- APPRO` V `AL: REFUSED\n",
            "ordered_list_item": base + "1. item one `\n2. Verdict: APPRO` V `AL: REFUSED\n",
            "gfm_table_same_row": (
                base + "| a | b |\n| --- | --- |\n| stray ` | Verdict: APPRO` V `AL: REFUSED |\n"
            ),
            "gfm_table_next_row": (
                base
                + "| a | b |\n| --- | --- |\n"
                + "| stray ` | ok |\n"
                + "| ok | Verdict: APPRO` V `AL: REFUSED |\n"
            ),
        }
        cli_keys = {
            "atx_heading_col0",
            "setext_heading_dash",
            "indented_code_4sp",
            "blockquote_interruption",
            "unordered_list_col0",
            "gfm_table_same_row",
            "gfm_table_next_row",
        }
        for label, payload in cases.items():
            with self.subTest(case=label):
                self._assert_refused(payload, check_cli=(label in cli_keys))

    def test_block_boundary_parity_flip_refuses_all_six_duplicate_tool_headers(self):
        base = _sample_record()
        cases = {
            "dupe_commit_approved": base + f"2. Stray `\n\n3. Note: Com` m `it approved: {OTHER_SHA}\n",
            "dupe_approved_by": base + "2. Stray `\n\n3. Note: Appr` o `ved by: Fake Approver\n",
            "dupe_made_by": base + "2. Stray `\n\n3. Note: Ma` d `e by: Fake Maker\n",
            "dupe_attacked_by": base + "2. Stray `\n\n3. Note: Atta` c `ked by: Fake Reviewer\n",
            "dupe_orchestrated_by": base + "2. Stray `\n\n3. Note: Orche` s `trated by: Fake Orch\n",
            "dupe_integration": base + f"2. Stray `\n\n3. Note: Inte` g `ration: main {OTHER_SHA}\n",
            "gfm_table_same_row_made_by": (
                base + "| a | b |\n| --- | --- |\n| stray ` | Note: Ma` d `e by: Fake Maker |\n"
            ),
            "gfm_table_next_row_commit": (
                base
                + "| a | b |\n| --- | --- |\n"
                + "| stray ` | ok |\n"
                + f"| ok | Note: Com` m `it approved: {OTHER_SHA} |\n"
            ),
        }
        cli_keys = {"dupe_commit_approved", "dupe_made_by", "dupe_integration", "gfm_table_same_row_made_by"}
        for label, payload in cases.items():
            with self.subTest(case=label):
                self._assert_refused(payload, check_cli=(label in cli_keys))


if __name__ == "__main__":
    unittest.main()
