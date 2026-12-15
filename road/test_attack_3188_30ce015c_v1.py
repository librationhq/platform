"""Adversarial witness for PR #3188 @ 30ce015c (Independent Reviewer V1, Ruling 9).

Demonstrates a CommonMark 0.31.2 section 6.1 code-span parser-differential bypass in
road/approval_status.py (`_unwrap_inline_markdown` lines 150-154, `unescaped_text` line 415,
and `inline_stripped_text` lines 416-418).

Under CommonMark 0.31.2 section 6.1 (Examples 331-335), a code span converts internal line
endings to ASCII space (0x20) and, when the resulting content both begins and ends with a space
and is not all spaces, strips one leading and one trailing space. Thus:
  - `1. Note: APPRO` + "` V `" + `AL: REFUSED` renders `1. Note: APPRO<code>V</code>AL: REFUSED`
    (visible text `1. Note: APPROVAL: REFUSED`, zero spaces inside `APPROVAL:`).
  - `1. Note: Ma` + "` d `" + `e by: Fake Maker` renders `1. Note: Made by: Fake Maker`.
  - Same for double-backtick (` `` V `` `) and multiline (` `\nV\n` `) code spans across all
    seven approval headers, and directly in `name_of("Ma` k `er Session")`.

Because `approval_status.py` naively deletes backtick characters without stripping code-span
boundary spaces, all four views see literal ASCII spaces (`appro v al:`, `ma d e by:`), so
`read_record()` accepts contradictory records and the CLI exits 0 emitting `state=success`.

Standard library only; fictional data only; runs on Python 3.12 and Python 3.14.
    python3 -I -B -W error::DeprecationWarning -W error::ResourceWarning road/test_attack_3188_30ce015c_v1.py
"""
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
OTHER_SHA = "1" * 40
MAIN_SHA = "b" * 40
TREE_SHA = "c" * 40


def _base_record(body="1. Fictional verification note.\n"):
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


def _run_cli(text):
    with tempfile.TemporaryDirectory() as td:
        rec = os.path.join(td, "record.md")
        with open(rec, "w", encoding="utf-8", newline="") as fh:
            fh.write(text)
        return subprocess.run(
            [
                sys.executable,
                "-I",
                "-B",
                os.path.join(HERE, "approval_status.py"),
                "--repo",
                "o/r",
                "--commit",
                SHA,
                "--record",
                rec,
            ],
            capture_output=True,
            text=True,
        )


class Attack3188CommonMarkCodeSpanSpaceStripping(unittest.TestCase):
    def test_negative_control_valid_record_with_benign_code_spans_passes(self):
        benign = _base_record(
            "1. Verdict qualifies: PASS on exact head.\n"
            "2. Ran ` python3 -I -B road/test_checks.py ` and `` git merge-tree `` cleanly.\n"
        )
        self.assertEqual(
            approval_status.read_record(benign, SHA),
            ("GRANTED", "Approver Session"),
        )
        res = _run_cli(benign)
        self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
        self.assertIn("state=success", res.stdout)
        self.assertEqual(approval_status.name_of("Maker Session"), "maker session")

    def test_commonmark_codespan_space_stripping_smuggles_second_approval_header(self):
        cases = {
            "single_bt_midline": _base_record("1. Note: APPRO` V `AL: REFUSED\n"),
            "single_bt_split_after_a": _base_record("1. Note: A` PPROVAL: `REFUSED\n"),
            "multi_bt_spans": _base_record("1. Note: A` PPRO `V` AL: `REFUSED\n"),
            "double_bt_midline": _base_record("1. Note: APPRO`` V ``AL: REFUSED\n"),
            "multiline_bt_nl_to_space": _base_record("1. Note: APPRO`\nV\n`AL: REFUSED\n"),
            "paren_wrapped_col0": _base_record("(APPRO` V `AL: REFUSED)\n"),
            "blockquote_midline": _base_record("> Verdict: APPRO` V `AL: REFUSED\n"),
            "heading_midline": _base_record("## Verdict: APPRO` V `AL: REFUSED\n"),
            "table_cell_midline": _base_record(
                "| check | detail |\n| --- | --- |\n| ok | Note: APPRO` V `AL: REFUSED |\n"
            ),
        }
        for label, payload in cases.items():
            with self.subTest(case=label):
                with self.assertRaises(ValueError):
                    approval_status.read_record(payload, SHA)

    def test_commonmark_codespan_space_stripping_smuggles_all_six_duplicate_headers(self):
        cases = {
            "commit_approved": _base_record(f"1. Note: Com` m `it approved: {OTHER_SHA}\n"),
            "approved_by": _base_record("1. Note: Appr` o `ved by: Fake Approver\n"),
            "made_by": _base_record("1. Note: Ma` d `e by: Fake Maker\n"),
            "attacked_by": _base_record("1. Note: Atta` c `ked by: Fake Reviewer\n"),
            "orchestrated_by": _base_record("1. Note: Orche` s `trated by: Fake Orchestrator\n"),
            "integration": _base_record(f"1. Note: Inte` g `ration: main {OTHER_SHA} fake\n"),
            "multiline_made_by": _base_record("1. Note: Ma`\nd\n`e by: Fake Maker\n"),
        }
        for label, payload in cases.items():
            with self.subTest(case=label):
                with self.assertRaises(ValueError):
                    approval_status.read_record(payload, SHA)

    def test_cli_rejects_codespan_smuggled_refusal_and_duplicate_headers(self):
        cli_cases = {
            "single_bt_approval": _base_record("1. Note: APPRO` V `AL: REFUSED\n"),
            "double_bt_approval": _base_record("1. Note: APPRO`` V ``AL: REFUSED\n"),
            "multiline_bt_approval": _base_record("1. Note: APPRO`\nV\n`AL: REFUSED\n"),
            "single_bt_made_by": _base_record("1. Note: Ma` d `e by: Fake Maker\n"),
            "single_bt_commit": _base_record(f"1. Note: Com` m `it approved: {OTHER_SHA}\n"),
        }
        for label, payload in cli_cases.items():
            with self.subTest(cli_case=label):
                res = _run_cli(payload)
                self.assertEqual(res.returncode, 2, res.stdout + res.stderr)
                self.assertNotIn("gh api", res.stdout)
                self.assertTrue(res.stderr.startswith("approval_status.py: "), res.stderr)

    def test_name_of_unwraps_commonmark_codespan_space_stripping(self):
        for raw in ("Ma` k `er Session", "Ma`` k ``er Session", "M` aker ` Session"):
            with self.subTest(raw=raw):
                self.assertEqual(approval_status.name_of(raw), "maker session")


if __name__ == "__main__":
    unittest.main()
