"""Adversarial attack witness for PR #3188 (head cfe3c158, Ruling 9 V1).

Fictional data only; standard library only; runs on Python 3.12 and Python 3.14.
Demonstrates two blocking defects in road/approval_status.py:
  1. Compatibility-form self-approval bypass & regression vs main (name_of() strips
     ASCII inline Markdown characters before NFKD decomposition, and header syntax
     checks run before NFKD while display emits NFKC).
  2. Unescaped pipe `|` allowed inside inline link destinations bypasses the
     pipe-spanning `](` link-tail guard in _validate_and_collect_link_tails().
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
MAIN_SHA = "b" * 40
TREE_SHA = "c" * 40


def _record(**overrides):
    fields = {
        "header": "APPROVAL: GRANTED",
        "commit": SHA,
        "approved_by": "Approver Session (Model B)",
        "made_by": "Maker Session",
        "attacked_by": "Reviewer Session",
        "orchestrated_by": "Orchestrator Session",
        "integration": f"main {MAIN_SHA} with head {SHA}, tree {TREE_SHA}",
        "body": "1. Fictional approval note.\n",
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
        f"{fields['body']}"
    )


def _run_cli(text, *, repo="o/r", commit=SHA):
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
                repo,
                "--commit",
                commit,
                "--record",
                rec,
            ],
            capture_output=True,
            text=True,
        )


class ApprovalStatusAttack3188V1(unittest.TestCase):
    def test_negative_controls_distinct_sessions_and_clean_table_pass(self):
        rec1 = _record(approved_by="Approver Session (Model B)", made_by="buildout_agent")
        self.assertEqual(approval_status.read_record(rec1, SHA), ("GRANTED", "Approver Session"))
        res1 = _run_cli(rec1)
        self.assertEqual(res1.returncode, 0, res1.stderr)
        self.assertIn("state=success", res1.stdout)

        rec2 = _record(approved_by="buildout_agent (Model B)", made_by="Maker Session")
        self.assertEqual(approval_status.read_record(rec2, SHA), ("GRANTED", "buildout_agent"))
        res2 = _run_cli(rec2)
        self.assertEqual(res2.returncode, 0, res2.stderr)

        rec3 = _record(body="| item | link |\n| --- | --- |\n| ok | [note](https://example.edu/ok) |\n")
        self.assertEqual(approval_status.read_record(rec3, SHA), ("GRANTED", "Approver Session"))
        res3 = _run_cli(rec3)
        self.assertEqual(res3.returncode, 0, res3.stderr)

    def test_finding1_compat_form_self_approval_bypass_and_header_md_smuggling(self):
        # 1a. Compatibility equivalence in name_of() must hold for all allowed header chars.
        compat_pairs = [
            ("fullwidth_underscore", "buildout\uff3fagent", "buildout_agent"),
            ("vertical_low_line", "buildout\ufe33agent", "buildout_agent"),
            ("wavy_low_line", "buildout\ufe4fagent", "buildout_agent"),
            ("fullwidth_brackets", "\uff3bMaker\uff3d", "[Maker]"),
            ("fullwidth_bang", "Maker\uff01Session", "Maker!Session"),
            ("fullwidth_backtick", "Maker\uff40Session", "Maker`Session"),
            ("greek_varia_backtick", "Maker\u1fefSession", "Maker`Session"),
        ]
        for label, compat, ascii_name in compat_pairs:
            with self.subTest(name_of_equiv=label):
                self.assertEqual(
                    approval_status.name_of(compat),
                    approval_status.name_of(ascii_name),
                )

        # 1b. Self-approval via compatibility substitution must be refused (both directions, all roles).
        self_approve_cases = {
            "maker_fullwidth_underscore": _record(
                approved_by="buildout\uff3fagent (Model B)", made_by="buildout_agent"
            ),
            "maker_reversed_fullwidth_underscore": _record(
                approved_by="buildout_agent (Model B)", made_by="buildout\uff3fagent"
            ),
            "maker_wavy_underscore": _record(
                approved_by="buildout\ufe4fagent (Model B)", made_by="buildout_agent"
            ),
            "attacker_fullwidth_underscore": _record(
                approved_by="reviewer\uff3fbot (Model B)", attacked_by="reviewer_bot"
            ),
            "orchestrator_fullwidth_underscore": _record(
                approved_by="orch\uff3fsession (Model B)", orchestrated_by="orch_session"
            ),
            "maker_fullwidth_brackets": _record(
                approved_by="\uff3bMaker\uff3d (Model B)", made_by="[Maker]"
            ),
            "maker_fullwidth_bang": _record(
                approved_by="Maker\uff011 (Model B)", made_by="Maker!1"
            ),
            "maker_greek_varia_backtick": _record(
                approved_by="Maker\u1fef1 (Model B)", made_by="Maker`1"
            ),
            # 1c. Compatibility-wrapped forbidden Markdown delimiters on line 3 must be refused
            # rather than bypassing header validation and materializing raw Markdown into display.
            "header_fullwidth_bold_self_approve": _record(
                approved_by="\uff0a\uff0aMaker Session\uff0a\uff0a", made_by="Maker Session"
            ),
            "header_fullwidth_italic_self_approve": _record(
                approved_by="\uff3fMaker Session\uff3f", made_by="Maker Session"
            ),
            "header_fullwidth_strike_self_approve": _record(
                approved_by="\uff5e\uff5eMaker Session\uff5e\uff5e", made_by="Maker Session"
            ),
            "header_fullwidth_code_self_approve": _record(
                approved_by="\uff40Maker Session\uff40", made_by="Maker Session"
            ),
        }
        for label, payload in self_approve_cases.items():
            with self.subTest(case=label):
                with self.assertRaises(ValueError):
                    approval_status.read_record(payload, SHA)
                res = _run_cli(payload)
                self.assertEqual(res.returncode, 2, res.stdout + res.stderr)
                self.assertNotIn("gh api", res.stdout)
                self.assertTrue(res.stderr.startswith("approval_status.py: "), res.stderr)

    def test_finding2_pipe_inside_link_destination_spans_gfm_table_cell(self):
        cases = {
            "pipe_in_url_allows_outer_bracket_across_pipe": _record(
                body="| h1 | h2 |\n| --- | --- |\n| [[x](https://example.edu/|y)z](https://example.org) | ok |\n"
            ),
            "pipe_in_url_splits_gfm_table_cell": _record(
                body="| h1 | h2 |\n| --- | --- |\n| [x](https://example.edu/|y) | ok |\n"
            ),
        }
        for label, payload in cases.items():
            with self.subTest(case=label):
                with self.assertRaises(ValueError):
                    approval_status.read_record(payload, SHA)
                res = _run_cli(payload)
                self.assertEqual(res.returncode, 2, res.stdout + res.stderr)
                self.assertNotIn("gh api", res.stdout)
                self.assertTrue(res.stderr.startswith("approval_status.py: "), res.stderr)


if __name__ == "__main__":
    unittest.main()
