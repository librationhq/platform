#!/usr/bin/env python3
"""Independent Ruling 9 V2 attack witness for PR #3188 head 7f33621e580c (road/approval_status.py).

Defects demonstrated on unmodified 7f33621e580c (fictional data only, stdlib only, Py 3.12 & 3.14):
  1. Boundary-smashing duplicate-header smuggling in body lines (CommonMark 0.31.2 / GFM):
     `unescaped_text` (line 412) and `inline_stripped_text` (lines 413-415) unconditionally delete
     visible non-alphanumeric separators (`!`, `\\`, intraword `_`, `` ` ``, `[`, `]`, `](url)`)
     via `_INLINE_STRIP_TRANS` without preserving a word boundary before matching
     `_BODY_ANYWHERE_HEADER_RE` / `_BODY_ANYWHERE_COMPACT_HEADER_RE` (lines 85-90), which require
     `(?:^|[^a-z0-9])`. Preceding any formatted or linked duplicate header with an alphanumeric word
     plus a stripped visible separator fuses the prefix onto the header keyword and defeats all four
     detection views for all six non-APPROVAL keys (`Commit approved:`, `Approved by:`, `Made by:`,
     `Attacked by:`, `Orchestrated by:`, `Integration:`) — in prose, blockquotes, GFM tables,
     soft-wraps, and pure link-free inline Markdown.
  2. Header-in-header duplicate smuggling inside lines 3-7 (bypassing lines 428-436):
     Literal `[` / `]` or single backtick + intraword `_` (all allowed in header lines 3-7) fuse a
     preceding alphanumeric token onto an embedded duplicate header in `inline_stripped_text` /
     `unescaped_text` (`v1[Made] by: Fake Maker`, `v1[Commit] approved: ...`,
     `Approver (v1[Made\\x1b[0m] by: Fake Maker)`), bypassing lines 428-436 and causing
     `approval_status.py --apply` to exit 0 and record `state=success`.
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


def _run_cli_apply(text, *, commit=SHA, repo="o/r"):
    with tempfile.TemporaryDirectory() as td:
        rec = os.path.join(td, "record.md")
        with open(rec, "w", encoding="utf-8", newline="") as fh:
            fh.write(text)
        bindir = os.path.join(td, "bin")
        os.makedirs(bindir)
        log = os.path.join(td, "gh.log")
        gh = os.path.join(bindir, "gh")
        with open(gh, "w", encoding="utf-8", newline="\n") as fh:
            fh.write(
                "#!/bin/sh\n"
                f'for a in "$@"; do printf "%s\\n" "$a"; done >> "{log}"\n'
                f'printf -- "---\\n" >> "{log}"\n'
                "exit 0\n"
            )
        os.chmod(gh, 0o755)
        env = dict(os.environ, PATH=bindir + os.pathsep + os.environ.get("PATH", ""))
        done = subprocess.run(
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
                "--apply",
            ],
            capture_output=True,
            text=True,
            env=env,
        )
        sent = []
        if os.path.exists(log):
            with open(log, encoding="utf-8") as fh:
                sent = [call.rstrip("\n").split("\n") for call in fh.read().split("---\n")[:-1]]
        return done.returncode, done.stdout, done.stderr, sent


class ApprovalStatusBoundarySmashingAttackTests(unittest.TestCase):
    def test_negative_control_clean_record_passes_and_unsmashed_dupes_fail(self):
        # Clean fictional record with legitimate prose ("Disintegration:" has no delimiter inside word)
        clean = _sample_record() + "2. Verified cleanly; Disintegration: none observed.\n"
        self.assertEqual(approval_status.read_record(clean, SHA), ("GRANTED", "Approver Session"))
        rc, out, err, sent = _run_cli_apply(clean)
        self.assertEqual((rc, err, len(sent)), (0, "", 1), out + err)
        self.assertIn("state=success", sent[0])

        # Calibration: the same duplicate patterns WITH a space before them ARE caught on 7f33621e
        for label, bad in (
            ("unsmashed_body_link", _sample_record() + "Checked! **[Made](https://example.com) by: Fake Maker**\n"),
            ("unsmashed_body_code", _sample_record() + "v1 `Approved` **by:** Fake Approver\n"),
            ("unsmashed_hdr_bracket", _sample_record(integration=f"main {MAIN_SHA} [Made] by: Fake Maker")),
        ):
            with self.subTest(control=label):
                with self.assertRaises(ValueError):
                    approval_status.read_record(bad, SHA)

    def test_body_boundary_smashing_duplicate_headers_are_refused(self):
        base = _sample_record()
        payloads = {
            # Visible `!` + CommonMark bold/italic + clean inline link across all 6 non-APPROVAL keys
            "bang_bold_link_commit": base + f"Checked!**[Commit](https://example.com) approved: {OTHER_SHA}**\n",
            "bang_bold_link_approved_by": base + "Checked!**[Approved](https://example.com) by: Fake Approver**\n",
            "bang_bold_link_made_by": base + "Checked!**[Made](https://example.com) by: Fake Maker**\n",
            "bang_bold_link_attacked_by": base + "Checked!**[Attacked](https://example.com) by: Fake Reviewer**\n",
            "bang_bold_link_orchestrated_by": base + "Checked!**[Orchestrated](https://example.com) by: Fake Orch**\n",
            "bang_bold_link_integration": base + "Checked!**[Integration](https://example.com): main fake**\n",
            # Pure CommonMark with ZERO links (inline code span + bold; intraword `_` + bold)
            "code_bold_approved_by": base + "v1`Approved` **by:** Fake Approver\n",
            "code_bold_commit": base + f"v1`Commit` **approved:** {OTHER_SHA}\n",
            "intraword_underscore_bold_made_by": base + "ok_**Made** **by:** Fake Maker\n",
            # Literal backslash escape `\\` + clean inline link
            "literal_backslash_link_made_by": base + "1\\\\[Made](https://example.com) by: Fake Maker\n",
            # GFM table cell, blockquote, and soft-wrapped adjacent links
            "table_bang_bold_link_made_by": base + "| Checked!**[Made](https://example.com) by: Fake Maker** |\n",
            "blockquote_bang_bold_link_made_by": base + "> Checked!**[Made](https://example.com) by: Fake Maker**\n",
            "softwrap_adjacent_links_made_by": base + "[1](https://example.com)[Made](https://example.org)\nby: Fake Maker\n",
        }
        for name, text in payloads.items():
            with self.subTest(payload=name):
                with self.assertRaises(ValueError, msg=f"boundary-smashed body duplicate header accepted: {name}"):
                    approval_status.read_record(text, SHA)

    def test_header_in_header_boundary_smashing_duplicate_headers_are_refused(self):
        payloads = {
            "hdr_line7_bracket_made_by": _sample_record(
                integration=f"main {MAIN_SHA} v1[Made] by: Fake Maker"
            ),
            "hdr_line7_bracket_commit": _sample_record(
                integration=f"main {MAIN_SHA} v1[Commit] approved: {OTHER_SHA}"
            ),
            "hdr_line7_bracket_approved_by": _sample_record(
                integration=f"main {MAIN_SHA} v1[Approved] by: Fake Approver"
            ),
            "hdr_line7_bracket_integration": _sample_record(
                integration=f"main {MAIN_SHA} v1[Integration] : main fake"
            ),
            "hdr_line7_underscore_single_bt_made_by": _sample_record(
                integration=f"main {MAIN_SHA} v1_Made` by: Fake Maker"
            ),
            "hdr_line3_ansi_bracket_made_by": _sample_record(
                approved_by="Approver (v1[Made\x1b[0m] by: Fake Maker)"
            ),
            "hdr_line4_bracket_commit": _sample_record(
                made_by=f"Maker Session (v1[Commit] approved: {OTHER_SHA})"
            ),
        }
        for name, text in payloads.items():
            with self.subTest(payload=name):
                with self.assertRaises(ValueError, msg=f"boundary-smashed header-in-header duplicate accepted: {name}"):
                    approval_status.read_record(text, SHA)

    def test_cli_apply_refuses_boundary_smashed_duplicate_headers(self):
        cases = {
            "cli_body_bang_bold_link_commit": _sample_record()
            + f"Checked!**[Commit](https://example.com) approved: {OTHER_SHA}**\n",
            "cli_body_code_bold_approved_by": _sample_record() + "v1`Approved` **by:** Fake Approver\n",
            "cli_hdr_line7_bracket_made_by": _sample_record(
                integration=f"main {MAIN_SHA} v1[Made] by: Fake Maker"
            ),
        }
        for name, text in cases.items():
            with self.subTest(cli_case=name):
                rc, out, err, sent = _run_cli_apply(text)
                self.assertEqual(rc, 2, f"{name}: CLI exited {rc}, sent={sent!r}, out={out!r}, err={err!r}")
                self.assertEqual(sent, [], f"{name}: CLI invoked gh api despite duplicate header: {sent!r}")
                self.assertNotIn("gh api", out)
                self.assertTrue(err.startswith("approval_status.py: "), err)


if __name__ == "__main__":
    unittest.main()
