"""Independent adversarial witness (V2) for PR #3257 (`ebd4f1da`) on `road/approval_status.py`.

Demonstrates a deterministic CommonMark 0.31.2 / GFM (§4.10) parser differential in
`_unwrap_code_spans()` and `read_record()` (`road/approval_status.py:151-217, 469-470, 487-497`):

`_unwrap_code_spans()` runs globally across the entire record (ignoring CommonMark block
boundaries, blank line 8 separating header and body, and GFM table pipe cell boundaries).
An earlier backtick run in a separate block, header line 7 (`Integration:`), or earlier GFM
table cell steals the opening backtick run of a real CommonMark §6.1 space-padded code span
in a later block/cell — or pairs across blocks with a trailing backtick run (even when EVERY
backtick length has an even count across the document) to swallow an inner code span — leaving
boundary spaces unstripped across all six `read_record()` views. On GitHub, the later block or
cell renders a second `APPROVAL: REFUSED` or duplicate tool header (`Commit approved:`,
`Approved by:`, `Made by:`, `Attacked by:`, `Orchestrated by:`, `Integration:`), while
`road/approval_status.py` accepts the record (CLI exit 0, `state=success`).

Standard library only; runs on Python 3.12 and Python 3.14; strictly fictional data.
    python3 -I -B road/test_attack_3257_ebd4f1da_v2.py
"""
import os
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
if os.path.isfile(os.path.join(HERE, "approval_status.py")) and HERE not in sys.path:
    sys.path.insert(0, HERE)

import approval_status  # noqa: E402

SHA = "a" * 40
OTHER_SHA = "1" * 40
MAIN_SHA = "b" * 40
TREE_SHA = "c" * 40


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
    )


def _run_cli(text, *, repo="o/r", commit=SHA):
    script = os.path.join(os.path.dirname(os.path.abspath(approval_status.__file__)), "approval_status.py")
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


class CrossBlockCodeSpanBypassWitnessTests(unittest.TestCase):
    def test_controls_benign_record_passes_and_single_block_codespan_attack_is_refused(self):
        # Positive control: clean record with benign space-padded code spans passes read_record & CLI.
        benign = (
            _sample_record()
            + "1. Verified ` python3 -I -B road/test_checks.py ` and `` git merge-tree `` cleanly.\n"
            + "2. Reviewed [docs](https://example.edu/ok) with zero conflicts.\n"
        )
        self.assertEqual(approval_status.read_record(benign, SHA), ("GRANTED", "Approver Session"))
        ok_cli = _run_cli(benign)
        self.assertEqual(ok_cli.returncode, 0, ok_cli.stderr)
        self.assertIn("state=success", ok_cli.stdout)

        # Negative control: single-paragraph space-padded code span without cross-block poisoning is already refused.
        single_block = _sample_record() + "1. Note: APPRO` V `AL: REFUSED\n"
        with self.assertRaises(ValueError):
            approval_status.read_record(single_block, SHA)
        bad_cli = _run_cli(single_block)
        self.assertEqual(bad_cli.returncode, 2, bad_cli.stdout + bad_cli.stderr)
        self.assertNotIn("gh api", bad_cli.stdout)

    def test_cross_block_unmatched_backtick_parity_poisoning_all_headers(self):
        """An unmatched backtick in a preceding CommonMark block (paragraph break, tight list,
        ATX/setext heading, thematic break, indented code block, blockquote boundary, or header
        line 7 `Integration:`) must not blind `_unwrap_code_spans()` on a real CommonMark §6.1
        space-padded code span in a later block."""
        base = _sample_record()
        cases = {
            # Paragraph break (\n\n): col-0, midline, double-backtick, multiline, and all 7 headers
            "para_break_1bt_col0_approval": base + "1. Note `\n\nAPPRO` V `AL: REFUSED\n",
            "para_break_1bt_midline_approval": base + "1. Note `\n\n2. Verdict: APPRO` V `AL: REFUSED\n",
            "para_break_2bt_col0_approval": base + "1. Note ``\n\nAPPRO`` V ``AL: REFUSED\n",
            "para_break_1bt_multiline_cs": base + "1. Note `\n\nAPPRO`\nV\n`AL: REFUSED\n",
            "para_break_1bt_commit": base + f"1. Note `\n\nCom` m `it approved: {OTHER_SHA}\n",
            "para_break_1bt_approved_by": base + "1. Note `\n\nAppr` o `ved by: Fake Approver\n",
            "para_break_1bt_made_by": base + "1. Note `\n\nMa` d `e by: Fake Maker\n",
            "para_break_1bt_attacked_by": base + "1. Note `\n\nAtta` c `ked by: Fake Reviewer\n",
            "para_break_1bt_orchestrated_by": base + "1. Note `\n\nOrche` s `trated by: Fake Orchestrator\n",
            "para_break_1bt_integration": base + f"1. Note `\n\nInte` g `ration: main {OTHER_SHA}\n",
            # Zero-blank-line CommonMark block boundaries
            "tight_unordered_list_1bt": base + "- Note `\n- APPRO` V `AL: REFUSED\n",
            "tight_ordered_list_1bt": base + "1. Note `\n2. APPRO` V `AL: REFUSED\n",
            "nested_blockquote_list_1bt": base + "> - Note `\n> - APPRO` V `AL: REFUSED\n",
            "atx_heading_1bt": base + "# Summary `\nAPPRO` V `AL: REFUSED\n",
            "atx_heading_2bt": base + "## Summary ``\nAPPRO`` V ``AL: REFUSED\n",
            "setext_heading_1bt": base + "Title `\n===\nAPPRO` V `AL: REFUSED\n",
            "thematic_break_1bt": base + "1. Note `\n***\nAPPRO` V `AL: REFUSED\n",
            "indented_code_spaces_1bt": base + "    code `\nAPPRO` V `AL: REFUSED\n",
            "indented_code_tab_1bt": base + "\tcode `\nAPPRO` V `AL: REFUSED\n",
            "blockquote_to_heading_1bt": base + "> Note `\n# APPRO` V `AL: REFUSED\n",
            "blockquote_to_list_1bt": base + "> Note `\n- APPRO` V `AL: REFUSED\n",
            "para_to_blockquote_1bt": base + "1. Note `\n> APPRO` V `AL: REFUSED\n",
            # Combined inline Markdown + cross-block parity poisoning
            "para_1bt_plus_emphasis": base + "1. Note `\n\n**APPRO**` V `**AL:** REFUSED\n",
            "para_1bt_plus_link": base + "1. Note `\n\n[APPRO](https://example.edu)` V `AL: REFUSED\n",
            "para_1bt_plus_escape": base + "1. Note `\n\nAPPRO` V `AL\\: REFUSED\n",
            "para_1bt_then_bq_multiline": base + "1. Note `\n\n> 2. Verdict: APPRO`\n> V\n> `AL: REFUSED\n",
            # Header line 7 (`Integration:`) single backtick crossing blank line 8 into body
            "header_line7_1bt_approval": _sample_record(integration=f"main {MAIN_SHA} `") + "APPRO` V `AL: REFUSED\n",
            "header_line7_1bt_made_by": _sample_record(integration=f"main {MAIN_SHA} `") + "Ma` d `e by: Fake Maker\n",
        }
        for label, payload in cases.items():
            with self.subTest(case=label):
                with self.assertRaises(ValueError, msg=f"cross-block bypass accepted: {label}"):
                    approval_status.read_record(payload, SHA)

    def test_gfm_table_cell_boundary_backtick_poisoning(self):
        """In GFM §4.10 tables, unescaped pipes split cells before inline code-span parsing.
        An unmatched backtick in an earlier cell or row must not pair across `|` into a later cell."""
        base = _sample_record()
        cases = {
            "gfm_same_row_1bt_approval": base + "| a | b |\n| --- | --- |\n| ` | Note: APPRO` V `AL: REFUSED |\n",
            "gfm_same_row_2bt_approval": base + "| a | b |\n| --- | --- |\n| `` | Note: APPRO`` V ``AL: REFUSED |\n",
            "gfm_same_row_1bt_made_by": base + "| a | b |\n| --- | --- |\n| ` | Note: Ma` d `e by: Fake Maker |\n",
            "gfm_3col_1bt_approval": base + "| a | b | c |\n| - | - | - |\n| ` | ok | Note: APPRO` V `AL: REFUSED |\n",
            "gfm_header_row_1bt_approval": base + "| a ` | b |\n| --- | --- |\n| ok | Note: APPRO` V `AL: REFUSED |\n",
            "gfm_prev_row_1bt_approval": base + "| a | b |\n| --- | --- |\n| ` | ok |\n| ok | Note: APPRO` V `AL: REFUSED |\n",
        }
        for label, payload in cases.items():
            with self.subTest(case=label):
                with self.assertRaises(ValueError, msg=f"GFM table bypass accepted: {label}"):
                    approval_status.read_record(payload, SHA)

    def test_balanced_even_backtick_cross_block_swallowing(self):
        """Even when EVERY backtick run length has an even count across the whole record,
        cross-block pairing swallows an inner code span of a different run length."""
        base = _sample_record()
        cases = {
            "even_2bt_swallows_1bt_para": base + "1. Note ``\n\nAPPRO` V `AL: REFUSED ``\n",
            "even_1bt_swallows_2bt_para": base + "1. Note `\n\nAPPRO`` V ``AL: REFUSED `\n",
            "even_2bt_swallows_1bt_made_by": base + "1. Note ``\n\nMa` d `e by: Fake Maker ``\n",
            "even_1bt_swallows_2bt_made_by": base + "1. Note `\n\nMa`` d ``e by: Fake Maker `\n",
            "even_2bt_swallows_1bt_tight_list": base + "- Note ``\n- APPRO` V `AL: REFUSED ``\n",
            "even_2bt_swallows_1bt_indented_code": base + "    code ``\nAPPRO` V `AL: REFUSED ``\n",
            "even_2bt_swallows_1bt_gfm_table": base + "| a | b |\n| --- | --- |\n| `` | Note: APPRO` V `AL: REFUSED `` |\n",
            "even_1bt_header7_swallows_2bt": _sample_record(integration=f"main {MAIN_SHA} `") + "APPRO`` V ``AL: REFUSED `\n",
        }
        for label, payload in cases.items():
            with self.subTest(case=label):
                with self.assertRaises(ValueError, msg=f"even-backtick cross-block bypass accepted: {label}"):
                    approval_status.read_record(payload, SHA)

    def test_cli_end_to_end_refuses_cross_block_and_table_smuggled_headers(self):
        """End-to-end CLI must exit 2 and emit no `gh api` status call on every bypass class."""
        base = _sample_record()
        cli_cases = {
            "cli_para_break_approval": base + "1. Note `\n\nAPPRO` V `AL: REFUSED\n",
            "cli_para_break_made_by": base + "1. Note `\n\nMa` d `e by: Fake Maker\n",
            "cli_tight_list_approval": base + "- Note `\n- APPRO` V `AL: REFUSED\n",
            "cli_atx_heading_approval": base + "# Summary `\nAPPRO` V `AL: REFUSED\n",
            "cli_indented_code_approval": base + "    code `\nAPPRO` V `AL: REFUSED\n",
            "cli_gfm_table_same_row": base + "| a | b |\n| --- | --- |\n| ` | Note: APPRO` V `AL: REFUSED |\n",
            "cli_header_line7_1bt": _sample_record(integration=f"main {MAIN_SHA} `") + "APPRO` V `AL: REFUSED\n",
            "cli_even_backtick_swallow": base + "1. Note ``\n\nAPPRO` V `AL: REFUSED ``\n",
        }
        for label, payload in cli_cases.items():
            with self.subTest(cli_case=label):
                res = _run_cli(payload)
                self.assertEqual(res.returncode, 2, f"{label}: stdout={res.stdout!r} stderr={res.stderr!r}")
                self.assertNotIn("gh api", res.stdout)
                self.assertTrue(res.stderr.startswith("approval_status.py: "), res.stderr)


if __name__ == "__main__":
    unittest.main()
