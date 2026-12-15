#!/usr/bin/env python3
"""Independent adversarial witness tests for PR #3188 (cfe3c158, Reviewer V2).

Fictional data only; standard library only; runs on Python 3.12 and Python 3.14.
Verifies:
  1. Positive/negative control: a clean approval record passes both read_record() and CLI.
  2. Finding 1 (BLOCKING): CommonMark 0.31.2 section 6.1 code-span leading/trailing space
     and line-ending stripping bypasses duplicate `APPROVAL:` and duplicate header refusal
     (both column-0 multiline standalone paragraphs and single-line mid-line forms).
  3. Finding 2 (BLOCKING): `Integration:` checks `isalnum()` after `_fold_d146()` casefolding
     instead of pre-casefold NFKC (unlike role headers), accepting combining-mark-only
     U+0345 (COMBINING GREEK YPOGEGRAMMENI) and U+037A (GREEK YPOGEGRAMMENI).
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


def _record(**overrides):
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


class Attack3188V2Witness(unittest.TestCase):
    def test_negative_control_clean_approval_record_passes(self):
        rec = _record() + (
            "2. **Integration tested:** `git merge-tree` clean (`0` conflicts).\n"
            "3. **Link:** See [docs](https://example.edu/Foo_(bar)).\n"
        )
        self.assertEqual(approval_status.read_record(rec, SHA), ("GRANTED", "Approver Session"))
        res = _run_cli(rec)
        self.assertEqual(res.returncode, 0, res.stderr)
        self.assertIn("state=success", res.stdout)

    def test_finding1_commonmark_6_1_code_span_space_and_newline_stripping_bypass(self):
        """CommonMark 0.31.2 §6.1 converts line endings inside a code span to spaces and
        strips one leading and one trailing space when both are present (and the content is
        not solely spaces), so each payload below renders verbatim in GitHub Flavored Markdown
        as a conflicting `APPROVAL: REFUSED` or duplicate header key."""
        base = _record()
        bypasses = {
            # Column-0 multiline standalone paragraphs (zero prefix): render as `APPROVAL: REFUSED`
            "col0_multiline_front_bt": base + "`\nAPPRO\n`VAL: REFUSED\n",
            "col0_multiline_back_bt": base + "APPRO`\nVAL\n`: REFUSED\n",
            "col0_multiline_double_bt": base + "``\nAPPRO\n``VAL: REFUSED\n",
            "col0_blockquote_multiline_bt": base + "> `\n> APPRO\n> `VAL: REFUSED\n",
            "col0_list_multiline_bt": base + "- `\n  APPRO\n  `VAL: REFUSED\n",
            # Column-0 multiline standalone bypasses for all six non-APPROVAL tool-read headers
            "col0_multiline_commit": base + f"`\nCom\n`mit approved: {OTHER_SHA}\n",
            "col0_multiline_approved_by": base + "`\nAp\n`proved by: Fake Approver\n",
            "col0_multiline_made_by": base + "`\nMa\n`de by: Fake Maker\n",
            "col0_multiline_attacked_by": base + "`\nAt\n`tacked by: Fake Reviewer\n",
            "col0_multiline_orchestrated_by": base + "`\nOr\n`chestrated by: Fake Orchestrator\n",
            "col0_multiline_integration": base + "`\nIn\n`tegration: fake integration\n",
            # Single-line mid-line space-padded code spans (any preceding word/cell/heading)
            "midline_space_front_bt": base + "2. Status: ` APPRO `VAL: REFUSED\n",
            "midline_space_back_bt": base + "2. Status: APPRO` VAL `: REFUSED\n",
            "midline_space_double_bt": base + "2. Status: `` APPRO ``VAL: REFUSED\n",
            "midline_space_made_by": base + "2. Note: ` Ma `de by: Fake Maker\n",
            "midline_space_commit": base + f"2. Note: ` Com `mit approved: {OTHER_SHA}\n",
            "midline_table_cell_bt": base + "| note ` APPRO `VAL: REFUSED |\n",
            "midline_heading_bt": base + "## Note ` APPRO `VAL: REFUSED\n",
        }
        for label, payload in bypasses.items():
            with self.subTest(read_record_case=label):
                with self.assertRaises(ValueError):
                    approval_status.read_record(payload, SHA)

        for label in (
            "col0_multiline_front_bt",
            "col0_multiline_back_bt",
            "col0_multiline_made_by",
            "col0_multiline_commit",
            "midline_space_front_bt",
            "midline_space_made_by",
        ):
            with self.subTest(cli_case=label):
                res = _run_cli(bypasses[label])
                self.assertEqual(res.returncode, 2, res.stdout + res.stderr)
                self.assertNotIn("gh api", res.stdout)
                self.assertTrue(res.stderr.startswith("approval_status.py: "), res.stderr)

        # Direct name_of() must also normalize CommonMark §6.1 code-span boundary spaces
        self.assertEqual(approval_status.name_of("` Ma `ker Session"), "maker session")
        self.assertEqual(approval_status.name_of("`\nMa\n`ker Session"), "maker session")

    def test_finding2_integration_and_name_of_refuse_u0345_and_u037a_combining_only(self):
        """U+0345 (COMBINING GREEK YPOGEGRAMMENI, Mn) and U+037A (GREEK YPOGEGRAMMENI, NFKD
        ' \\u0345') hold zero alphanumeric characters under NFKC but fold to U+03B9 ('ι', Ll)
        under Unicode casefold. Role lines already reject both via pre-casefold NFKC;
        Integration: and name_of() must reject them consistently."""
        for label, value in (
            ("u0345_bare", "\u0345"),
            ("u0345_padded", "  \u0345  "),
            ("u037a_bare", "\u037a"),
        ):
            payload = _record(integration=value)
            with self.subTest(read_record_case=label):
                with self.assertRaises(ValueError):
                    approval_status.read_record(payload, SHA)
            with self.subTest(cli_case=label):
                res = _run_cli(payload)
                self.assertEqual(res.returncode, 2, res.stdout + res.stderr)
                self.assertNotIn("gh api", res.stdout)
                self.assertTrue(res.stderr.startswith("approval_status.py: "), res.stderr)

        self.assertEqual(approval_status.name_of("\u0345"), "")
        self.assertEqual(approval_status.name_of("\u037a"), "")
        self.assertEqual(approval_status.name_of("&#x0345;"), "")


if __name__ == "__main__":
    unittest.main()
