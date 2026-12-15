"""Witness for PR #3188 Round 2 (7f33621e): Integration: accepts non-alphanumeric combining U+0345 / U+037A.

road/approval_status.py lines 470-480 check pre-casefold NFKC `any(c.isalnum() ...)` on all four role headers
(`Approved by:`, `Made by:`, `Attacked by:`, `Orchestrated by:`) specifically rejecting U+0345
(COMBINING GREEK YPOGEGRAMMENI, category Mn) and U+037A (GREEK YPOGEGRAMMENI, NFKD/NFKC `' \u0345'`), whose
pre-casefold NFKC forms contain zero alphanumeric characters.

However, lines 495-500 validate `Integration:` solely after `_fold_d146()`, which casefolds U+0345 to
U+03B9 (`ι`, alphanumeric). Consequently, an approval record with a visually blank `Integration:\u0345`
(attaching a nonspacing combining mark onto the colon), `Integration: \u0345`, `Integration: ---\u0345`,
or `Integration: \u037a` passes `read_record()` and exits 0 via the CLI to emit `state=success`.

Fictional data only. Standard library only; runs on Python 3.12 and Python 3.14.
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


class Attack3188V1IntegrationCombiningBypass(unittest.TestCase):
    def test_negative_controls_valid_record_and_role_guards(self):
        """Passing controls: valid Integration passes; U+0345/U+037A roles and U+0323 Integration are already refused."""
        valid = _record()
        self.assertEqual(approval_status.read_record(valid, SHA), ("GRANTED", "Approver Session"))
        res = _run_cli(valid)
        self.assertEqual(res.returncode, 0, res.stderr)
        self.assertIn("state=success", res.stdout)

        for field in ("approved_by", "made_by", "attacked_by", "orchestrated_by"):
            for bad in ("\u0345", "\u037a"):
                with self.subTest(role_control=field, char=ascii(bad)):
                    with self.assertRaises(ValueError):
                        approval_status.read_record(_record(**{field: bad}), SHA)

        # Control: another nonspacing combining mark (U+0323 COMBINING DOT BELOW) is already refused in Integration:.
        with self.assertRaises(ValueError):
            approval_status.read_record(_record(integration="\u0323"), SHA)

    def test_integration_rejects_non_alnum_combining_ypogegrammeni(self):
        """Attack: Integration: with only U+0345 or U+037A must be refused by read_record() and CLI (exit 2)."""
        cases = {
            "attached_to_colon_u0345": _record().replace(
                f"Integration: main {MAIN_SHA} with head {SHA}, tree {TREE_SHA}\n",
                "Integration:\u0345\n",
                1,
            ),
            "spaced_u0345": _record(integration="\u0345"),
            "punct_plus_u0345": _record(integration="---\u0345"),
            "spacing_ypogegrammeni_u037a": _record(integration="\u037a"),
        }
        for label, payload in cases.items():
            with self.subTest(case=label):
                with self.assertRaises(ValueError, msg=f"{label} unexpectedly passed read_record()"):
                    approval_status.read_record(payload, SHA)
                res = _run_cli(payload)
                self.assertEqual(res.returncode, 2, f"{label} exited {res.returncode}: {res.stdout}{res.stderr}")
                self.assertNotIn("gh api", res.stdout)
                self.assertTrue(res.stderr.startswith("approval_status.py: "), res.stderr)


if __name__ == "__main__":
    unittest.main()
