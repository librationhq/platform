"""Adversarial witness for PR #3257 Round 2 (head 4824d6096e766655166b4d0e4587e1427808efb2, V2).

Demonstrates that the four Unicode Miao invisible combining tone-positioning marks
U+16F8F..U+16F92 (MIAO TONE RIGHT, MIAO TONE TOP RIGHT, MIAO TONE ABOVE, MIAO TONE BELOW;
General Category Mn, Canonical Combining Class 0, Unicode Standard section 18.10) are omitted
from `_INVISIBLE_MN` in `road/approval_status.py`. Because `chr(cp).isprintable()` is True
for Mn, they bypass `_check_character_hygiene()`, `_strip_invisibles()`, `name_of()`,
`read_record()`, `shown()`, and the CLI (`approval_status.py`), permitting:
  1. Self-approval bypass against Made by / Attacked by / Orchestrated by (with raw
     unescaped U+16F8F..U+16F92 emitted into the GitHub `approval` status description).
  2. Smuggling a second `APPROVAL: REFUSED` line in the record body.
  3. Smuggling duplicate tool headers for all six non-APPROVAL header keys.

Standard library only; runs on Python 3.12 and Python 3.14.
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

SCRIPT = os.path.abspath(approval_status.__file__)
SHA = "a" * 40
OTHER_SHA = "1" * 40
MAIN_SHA = "b" * 40
TREE_SHA = "c" * 40

MIAO_INVISIBLE_MARKS = (
    ("u16f8f_right", "\U00016f8f"),
    ("u16f90_top_right", "\U00016f90"),
    ("u16f91_above", "\U00016f91"),
    ("u16f92_below", "\U00016f92"),
)


def _sample_record(body="1. Fictional approval note.\n", **overrides):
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
                SCRIPT,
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


class TestMiaoInvisibleMarksBypass(unittest.TestCase):
    def test_controls_valid_records_pass_and_known_invisible_mn_blocked(self):
        """Positive and negative controls: valid records pass; already-blocked invisible Mn fails."""
        valid = _sample_record(
            body="1. Verified ` python3 -I -B road/test_approval_status_s9.py ` cleanly.\n"
        )
        self.assertEqual(approval_status.read_record(valid, SHA), ("GRANTED", "Approver Session"))
        res = _run_cli(valid)
        self.assertEqual(res.returncode, 0, res.stderr)
        self.assertIn("state=success", res.stdout)

        # Negative control: SignWriting U+1DA9B and Brahmi U+1107F are already stripped & refused.
        self.assertEqual(approval_status.name_of("Maker\U0001da9b Session"), "maker session")
        self.assertEqual(approval_status.name_of("Maker\U0001107f Session"), "maker session")
        for blocked in (
            _sample_record(approved_by="Maker\U0001da9b Session"),
            _sample_record(body="2. Verdict: APPRO\U0001da9bVAL: REFUSED\n"),
            _sample_record(approved_by="Maker\U0001107f Session"),
        ):
            with self.assertRaises(ValueError):
                approval_status.read_record(blocked, SHA)

    def test_miao_invisible_marks_stripped_in_name_of(self):
        """Invisible Miao positioning marks U+16F8F..U+16F92 must be stripped by name_of()."""
        for label, mark in MIAO_INVISIBLE_MARKS:
            with self.subTest(mark=label):
                self.assertEqual(
                    approval_status.name_of(f"Maker{mark} Session"),
                    "maker session",
                    f"{label} survived name_of() normalization",
                )

    def test_miao_invisible_marks_cannot_bypass_self_approval_read_record_and_cli(self):
        """Self-approval via U+16F8F..U+16F92 must be refused by read_record() and CLI (exit 2)."""
        cases = {
            "maker_u16f8f": _sample_record(approved_by="Maker\U00016f8f Session (Model B)"),
            "attacker_u16f90": _sample_record(approved_by="Reviewer\U00016f90 Session (Model B)"),
            "orchestrator_u16f91": _sample_record(approved_by="Orchestrator\U00016f91 Session (Model B)"),
            "maker_u16f92": _sample_record(approved_by="Ma\U00016f92ker Session (Model B)"),
        }
        for label, payload in cases.items():
            with self.subTest(case=label):
                with self.assertRaises(ValueError, msg=f"read_record() admitted self-approval {label}"):
                    approval_status.read_record(payload, SHA)
                res = _run_cli(payload)
                self.assertEqual(res.returncode, 2, f"CLI exited {res.returncode}: {res.stdout}{res.stderr}")
                self.assertNotIn("gh api", res.stdout)
                self.assertTrue(res.stderr.startswith("approval_status.py: "), res.stderr)

    def test_miao_invisible_marks_cannot_smuggle_second_approval_line(self):
        """Second APPROVAL: REFUSED split by U+16F8F..U+16F92 must be refused by read_record() and CLI."""
        cases = {}
        for label, mark in MIAO_INVISIBLE_MARKS:
            cases[f"col0_{label}"] = _sample_record(body=f"APPRO{mark}VAL: REFUSED\n")
            cases[f"midline_{label}"] = _sample_record(body=f"2. Verdict: APPRO{mark}VAL: REFUSED\n")
            cases[f"quoted_{label}"] = _sample_record(body=f"> APPRO{mark}VAL: REFUSED\n")
            cases[f"table_{label}"] = _sample_record(
                body=f"| status | detail |\n| --- | --- |\n| ok | APPRO{mark}VAL: REFUSED |\n"
            )
        for name, payload in cases.items():
            with self.subTest(case=name):
                with self.assertRaises(ValueError, msg=f"read_record() admitted smuggled APPROVAL: {name}"):
                    approval_status.read_record(payload, SHA)
        for key in ("col0_u16f8f_right", "midline_u16f90_top_right", "quoted_u16f91_above", "table_u16f92_below"):
            with self.subTest(cli_case=key):
                res = _run_cli(cases[key])
                self.assertEqual(res.returncode, 2, f"CLI exited {res.returncode}: {res.stdout}{res.stderr}")
                self.assertNotIn("gh api", res.stdout)
                self.assertTrue(res.stderr.startswith("approval_status.py: "), res.stderr)

    def test_miao_invisible_marks_cannot_smuggle_duplicate_tool_headers(self):
        """Duplicate tool headers split by U+16F8F..U+16F92 must be refused across all 6 keys."""
        cases = {
            "body_commit": _sample_record(body=f"2. Note: Com\U00016f8fmit approved: {OTHER_SHA}\n"),
            "body_approved_by": _sample_record(body="2. Note: Appr\U00016f90oved by: Fake Approver\n"),
            "body_made_by": _sample_record(body="2. Note: Ma\U00016f91de by: Fake Maker\n"),
            "body_attacked_by": _sample_record(body="2. Note: Atta\U00016f92cked by: Fake Reviewer\n"),
            "body_orchestrated_by": _sample_record(body="2. Note: Orche\U00016f8fstrated by: Fake Orch\n"),
            "body_integration": _sample_record(body=f"2. Note: Inte\U00016f90gration: main {OTHER_SHA}\n"),
            "header_nested_made_by": _sample_record(approved_by="Approver (Ma\U00016f91de by: Fake Maker)"),
        }
        for name, payload in cases.items():
            with self.subTest(case=name):
                with self.assertRaises(ValueError, msg=f"read_record() admitted duplicate header {name}"):
                    approval_status.read_record(payload, SHA)
                res = _run_cli(payload)
                self.assertEqual(res.returncode, 2, f"CLI exited {res.returncode}: {res.stdout}{res.stderr}")
                self.assertNotIn("gh api", res.stdout)
                self.assertTrue(res.stderr.startswith("approval_status.py: "), res.stderr)


if __name__ == "__main__":
    unittest.main()
