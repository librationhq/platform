"""Adversarial witness tests for PR #3125 (0e8cf1c6) hardening of road/approval_status.py.

Fictional data only; standard library only; runs on Python 3.12 and Python 3.14.
Drives both road/approval_status.read_record() and the real CLI entry point
(`road/approval_status.py --repo ... --commit ... --record ... --apply`) with a fake `gh` on PATH.

Three blocking bypasses demonstrated against unmodified 0e8cf1c6:
1. Unicode Bidirectional override/isolate controls (U+202A..U+202E, U+2066..U+2069) pass
   _check_character_hygiene() and are stripped by _strip_invisibles(), allowing Trojan Source
   visual spoofing of `APPROVAL: REFUSED`, duplicate body headers, and visual self-approval
   where `Made by:` visually matches `Approved by:` while CLI exits 0 and posts `state=success`.
2. _para_has_inline_math() checks Python's Unicode `.isspace()` instead of ASCII whitespace,
   so Unicode Zs spaces (U+00A0 NBSP, U+200A Hair Space, U+205F Medium Mathematical Space, etc.)
   immediately after opening `$` or before closing `$` bypass the closed-positive GFM MathJax
   gate completely — both for body `APPROVAL: REFUSED`/`Made by:` smuggling and for header
   self-approval (`Approved by: Maker$\u00a0{}$ Session` vs `Made by: Maker Session`).
3. Duplicate-header detection for the six non-APPROVAL keys (`Commit approved:`, `Approved by:`,
   `Made by:`, `Attacked by:`, `Orchestrated by:`, `Integration:`) checks single physical lines
   only, so CommonMark soft-wrapped headers across a newline (paragraph, blockquote, list item,
   or setext heading) exit 0 and post `state=success`.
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


class ApprovalStatusAttack3125V2(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.dir = os.path.realpath(self._tmp.name)
        self.bin_dir = os.path.join(self.dir, "bin")
        self.gh_log = os.path.join(self.dir, "gh.log")
        os.makedirs(self.bin_dir, exist_ok=True)
        gh_path = os.path.join(self.bin_dir, "gh")
        with open(gh_path, "w", encoding="utf-8") as fh:
            fh.write(
                f'#!/bin/sh\nfor a in "$@"; do printf "%s\\n" "$a"; done >> "{self.gh_log}"\n'
                f'printf -- "---\\n" >> "{self.gh_log}"\nexit 0\n'
            )
        os.chmod(gh_path, 0o755)

    def _run_cli_apply(self, text, *, repo="o/r", commit=SHA):
        rec_path = os.path.join(self.dir, "record.md")
        with open(rec_path, "w", encoding="utf-8", newline="") as fh:
            fh.write(text)
        if os.path.exists(self.gh_log):
            os.remove(self.gh_log)
        env = dict(os.environ, PATH=self.bin_dir + os.pathsep + os.environ.get("PATH", ""))
        res = subprocess.run(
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
                rec_path,
                "--apply",
            ],
            capture_output=True,
            text=True,
            env=env,
        )
        sent = []
        if os.path.exists(self.gh_log):
            with open(self.gh_log, encoding="utf-8") as fh:
                sent = [call.rstrip("\n").split("\n") for call in fh.read().split("---\n")[:-1]]
            os.remove(self.gh_log)
        return res.returncode, res.stdout, res.stderr, sent

    def _assert_refused(self, label, text):
        with self.subTest(case=label):
            code, out, err, sent = self._run_cli_apply(text)
            self.assertEqual(
                (code, sent),
                (2, []),
                f"{label}: CLI --apply exited {code} and sent {sent!r} (stdout={out!r}, stderr={err!r})",
            )
            self.assertNotIn("gh api", out)
            self.assertTrue(err.startswith("approval_status.py: "), err)
            with self.assertRaises(ValueError, msg=f"{label}: read_record() unexpectedly accepted payload"):
                approval_status.read_record(text, SHA)

    def test_00_negative_control_valid_record_and_known_rejections(self):
        """Passing negative control: valid fictional record posts success; already-guarded payloads exit 2."""
        good = _sample_record()
        self.assertEqual(approval_status.read_record(good, SHA), ("GRANTED", "Approver Session"))
        code, out, err, sent = self._run_cli_apply(good)
        self.assertEqual((code, err), (0, ""))
        self.assertEqual(len(sent), 1)
        self.assertIn("state=success", sent[0])
        self.assertIn("description=approved by Approver Session", sent[0])

        self._assert_refused("control_literal_second_approval", good + "APPROVAL: REFUSED\n")
        self._assert_refused("control_ascii_mathjax_split", good + "APPRO${}$VAL: REFUSED\n")
        self._assert_refused("control_same_line_duplicate_made_by", good + "Made by: Fake Maker\n")

    def test_01_bidi_override_trojan_source_visual_spoofing_refused(self):
        """Unicode Bidi override/isolate controls must be rejected, not stripped after visual inversion."""
        base = _sample_record()
        cases = {
            "rlo_body_approval_refused": base + "\u202eDESUFER :LAVORPPA\u202c\n",
            "rli_rlo_body_approval_refused": base + "\u2067\u202eDESUFER :LAVORPPA\u202c\u2069\n",
            "rlo_body_made_by": base + "\u202erekaM ekaF :yb edaM\u202c\n",
            "rlo_self_approval_in_made_by": _sample_record(
                approved_by="Approver Session",
                made_by="\u202enoisseS revorppA\u202c",
            ),
            "rlo_self_approval_in_approved_by": _sample_record(
                approved_by="\u202enoisseS rekaM\u202c",
                made_by="Maker Session",
            ),
        }
        for label, text in cases.items():
            self._assert_refused(label, text)

    def test_02_mathjax_unicode_zs_space_inline_dollar_bypass_refused(self):
        """Unicode Zs spaces adjacent to `$` must not exempt paired `$...$` inline MathJax delimiters."""
        base = _sample_record()
        cases = {
            "nbsp_after_open_dollar_approval": base + "$\u00a0\\text{APPRO}\\text{VAL: REFUSED}$\n",
            "nbsp_before_close_dollar_approval": base + "$\\text{APPRO}\\text{VAL: REFUSED}\u00a0$\n",
            "hairspace_after_open_dollar_approval": base + "$\u200a\\text{APPRO}\\text{VAL: REFUSED}$\n",
            "medmathspace_after_open_dollar_approval": base + "$\u205f\\text{APPRO}\\text{VAL: REFUSED}$\n",
            "nbsp_empty_group_split_approval": base + "APPRO$\u00a0{}$VAL: REFUSED\n",
            "nbsp_close_empty_group_split_approval": base + "APPRO${}\u00a0$VAL: REFUSED\n",
            "nbsp_mathjax_duplicate_made_by": base + "$\u00a0\\text{Made by: Fake Maker}$\n",
            "nbsp_mathjax_header_self_approval": _sample_record(
                approved_by="Maker$\u00a0{}$ Session",
                made_by="Maker Session",
            ),
        }
        for label, text in cases.items():
            self._assert_refused(label, text)

    def test_03_commonmark_softwrap_multiline_duplicate_headers_refused(self):
        """CommonMark soft-wrapped duplicate header lines must be refused across all six non-APPROVAL keys."""
        base = _sample_record()
        cases = {
            "softwrap_commit_approved": base + f"Commit\napproved: {OTHER_SHA}\n",
            "softwrap_approved_by": base + "Approved\nby: Fake Approver\n",
            "softwrap_made_by": base + "Made\nby: Fake Maker\n",
            "softwrap_attacked_by": base + "Attacked\nby: Fake Reviewer\n",
            "softwrap_orchestrated_by": base + "Orchestrated\nby: Fake Orchestrator\n",
            "softwrap_integration": base + "Integration\n: main fake\n",
            "softwrap_blockquote_made_by": base + "> Made\n> by: Fake Maker\n",
            "softwrap_list_approved_by": base + "- Approved\n  by: Fake Approver\n",
            "softwrap_setext_made_by": base + "Made\nby: Fake Maker\n===\n",
        }
        for label, text in cases.items():
            self._assert_refused(label, text)


if __name__ == "__main__":
    unittest.main()
