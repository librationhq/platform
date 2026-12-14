"""Positive, adversarial, and negative-control tests for section 9 road/approval_status.py hardening.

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
BLANK_FILLERS = ("\u115f", "\u1160", "\u3164", "\uffa0", "\u2800")


def _sample_approval_record(**overrides):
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


class ApprovalStatusHardeningTests(unittest.TestCase):
    def test_fullwidth_parens_and_empty_integration_are_blocked(self):
        self.assertEqual(approval_status.name_of("Orchestrator Session \uff08Model A\uff09"), "orchestrator session")
        self.assertEqual(approval_status.name_of("\uff08only a parenthesis\uff09"), "")
        self.assertEqual(approval_status.name_of("\u200b\u034f\uff08only a parenthesis\uff09"), "")
        self.assertEqual(
            approval_status.name_of("Orchestrator\u200b Session \uff08Model A\uff09"),
            "orchestrator session",
        )

        for bad_approver in (
            "Orchestrator Session \uff08Model A\uff09",
            "Maker Session \uff08Model A\uff09",
            "Reviewer Session \uff08Model A\uff09",
            "\uff08only a parenthesis\uff09",
            "\u200b\uff08only a parenthesis\uff09",
        ):
            with self.subTest(bad_approver=ascii(bad_approver)):
                with self.assertRaises(ValueError):
                    approval_status.read_record(_sample_approval_record(approved_by=bad_approver), SHA)

        for bad_integration in ("\u200b", "   ", ".", "---", "\ufeff\u200b...", "\u3164", "\u2800", "\x00"):
            with self.subTest(bad_integration=ascii(bad_integration)):
                with self.assertRaises(ValueError):
                    approval_status.read_record(_sample_approval_record(integration=bad_integration), SHA)

        # Negative controls: valid records continue to pass cleanly.
        self.assertEqual(
            approval_status.read_record(_sample_approval_record(), SHA),
            ("GRANTED", "Approver Session"),
        )
        self.assertEqual(
            approval_status.read_record(
                _sample_approval_record(approved_by="Approver Session \uff08Model B\uff09"),
                SHA,
            ),
            ("GRANTED", "Approver Session"),
        )

    def test_cc_controls_braille_blank_and_non_alnum_roles_are_blocked(self):
        self.assertEqual(approval_status.name_of("Maker\x00 Session"), "maker session")
        self.assertEqual(approval_status.name_of("Maker\x07 Session"), "maker session")
        self.assertEqual(approval_status.name_of("Maker\x7f Session"), "maker session")
        self.assertEqual(approval_status.name_of("\u2800 (Model B)"), "")

        bad_records = {
            "nul self-approval vs maker": _sample_approval_record(approved_by="Maker\x00 Session"),
            "bel self-approval vs maker": _sample_approval_record(approved_by="Maker\x07 Session"),
            "del self-approval vs maker": _sample_approval_record(approved_by="Maker\x7f Session"),
            "nul in body APPROVAL line": _sample_approval_record() + "APPROVAL\x00: REFUSED\n",
            "bel in body APPROVAL line": _sample_approval_record() + "APPROVAL\x07: REFUSED\n",
            "braille blank in body APPROVAL line": _sample_approval_record() + "APPROVAL\u2800: REFUSED\n",
            "dot approver": _sample_approval_record(approved_by=". (Model B)"),
            "braille blank approver": _sample_approval_record(approved_by="\u2800 (Model B)"),
            "dot maker": _sample_approval_record(made_by="."),
            "braille blank attacker": _sample_approval_record(attacked_by="\u2800"),
            "punctuation orchestrator": _sample_approval_record(orchestrated_by="---"),
        }
        for label, record in bad_records.items():
            with self.subTest(label=label):
                with self.assertRaises(ValueError):
                    approval_status.read_record(record, SHA)

        # Preserve raw display bytes for scan.shown() on distinct approver names containing escape bytes.
        answer, display = approval_status.read_record(
            _sample_approval_record(approved_by="Approver\x1b[0m Session (Model B)"),
            SHA,
        )
        self.assertEqual(answer, "GRANTED")
        self.assertEqual(display, "Approver\x1b[0m Session")

    def test_whitespace_controls_nonchars_and_header_injection_are_blocked(self):
        ws_controls = ("\x0b", "\x0c", "\r", "\x1c", "\x1d", "\x1e", "\x1f", "\x85", "\u2800", "\u3164")
        for ch in ws_controls:
            with self.subTest(ws_control=ascii(ch)):
                self.assertEqual(approval_status.name_of(f"Maker{ch}Session"), "maker session")
                with self.assertRaisesRegex(ValueError, "made the change"):
                    approval_status.read_record(_sample_approval_record(approved_by=f"Maker{ch}Session"), SHA)

        with tempfile.TemporaryDirectory() as tmp:
            for ch in ("\x0b", "\x0c", "\r", "\x85", "\u2800"):
                with self.subTest(cli_ws=ascii(ch)):
                    rec = os.path.join(tmp, f"rec_{ord(ch):x}.md")
                    with open(rec, "w", encoding="utf-8", newline="") as fh:
                        fh.write(_sample_approval_record(approved_by=f"Maker{ch}Session"))
                    with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()) as err:
                        code = approval_status.main(["--repo", "o/r", "--commit", SHA, "--record", rec])
                    self.assertEqual(code, 2)
                    self.assertIn("made the change", err.getvalue())

        self.assertEqual(approval_status.name_of("Maker\ufdd0 Session"), "maker session")
        for label, record in {
            "nonchar self-approval": _sample_approval_record(approved_by="Maker\ufdd0 Session"),
            "nonchar in body APPROVAL": _sample_approval_record() + "APPROVAL\ufdd0: REFUSED\n",
            "tab before colon APPROVAL": _sample_approval_record() + "APPROVAL\t: REFUSED\n",
            "hair space before colon APPROVAL": _sample_approval_record() + "APPROVAL\u200a: REFUSED\n",
            "braille blank before colon APPROVAL": _sample_approval_record() + "APPROVAL\u2800: REFUSED\n",
            "newline before colon APPROVAL": _sample_approval_record() + "APPROVAL\n: REFUSED\n",
            "cr injected duplicate Made by in body": _sample_approval_record() + "note\rMade by: Other\n",
            "u2028 injected duplicate Made by in body": _sample_approval_record() + "note\u2028Made by: Other\n",
            "u2029 injected duplicate Made by in body": _sample_approval_record() + "note\u2029Made by: Other\n",
            "cr injected duplicate Made by in header": _sample_approval_record(
                approved_by="Approver Session\rMade by: Other"
            ),
            "u2028 injected duplicate Made by in header": _sample_approval_record(
                integration=f"main {MAIN_SHA}\u2028Made by: Other"
            ),
        }.items():
            with self.subTest(label=label):
                with self.assertRaises(ValueError):
                    approval_status.read_record(record, SHA)

        # Negative control: CRLF approval record continues to pass both read_record() and CLI main().
        crlf_record = _sample_approval_record().replace("\n", "\r\n")
        self.assertEqual(approval_status.read_record(crlf_record, SHA), ("GRANTED", "Approver Session"))
        with tempfile.TemporaryDirectory() as tmp:
            rec = os.path.join(tmp, "crlf.md")
            with open(rec, "w", encoding="utf-8", newline="") as fh:
                fh.write(crlf_record)
            with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
                code = approval_status.main(["--repo", "o/r", "--commit", SHA, "--record", rec])
            self.assertEqual(code, 0)

    def test_all_blank_fillers_blocked_mid_word_between_words_and_in_body_headers(self):
        for filler in BLANK_FILLERS:
            with self.subTest(filler=ascii(filler)):
                # Mid-word filler self-approval (Mak<filler>er Session == Maker Session)
                with self.assertRaisesRegex(ValueError, "made the change"):
                    approval_status.read_record(_sample_approval_record(approved_by=f"Mak{filler}er Session"), SHA)
                # Between-words filler self-approval (Maker<filler>Session == Maker Session)
                with self.assertRaisesRegex(ValueError, "made the change"):
                    approval_status.read_record(_sample_approval_record(approved_by=f"Maker{filler}Session"), SHA)
                # Collapsed-word filler self-approval (Session<filler>Alpha == SessionAlpha)
                with self.assertRaisesRegex(ValueError, "made the change"):
                    approval_status.read_record(
                        _sample_approval_record(approved_by=f"Session{filler}Alpha", made_by="SessionAlpha"),
                        SHA,
                    )
                # Cross-mode filler self-approval (Mak<filler>er Session vs Maker<filler>Session)
                with self.assertRaisesRegex(ValueError, "made the change"):
                    approval_status.read_record(
                        _sample_approval_record(approved_by=f"Mak{filler}er Session", made_by=f"Maker{filler}Session"),
                        SHA,
                    )
                # Mid-word filler vs orchestrator and attacker
                with self.assertRaisesRegex(ValueError, "orchestrated the change"):
                    approval_status.read_record(
                        _sample_approval_record(approved_by=f"Orch{filler}estrator Session"),
                        SHA,
                    )
                with self.assertRaisesRegex(ValueError, "attacked the change"):
                    approval_status.read_record(
                        _sample_approval_record(approved_by=f"Rev{filler}iewer Session"),
                        SHA,
                    )
                # Body APPROVAL: and duplicate header spoofing with mid-word and pre-colon fillers
                for body_line in (
                    f"APPRO{filler}VAL: REFUSED\n",
                    f"APPROVAL{filler}: REFUSED\n",
                    f"Ma{filler}de by: Other\n",
                    f"Made by{filler}: Other\n",
                    f"Made{filler}by: Other\n",
                ):
                    with self.assertRaises(ValueError, msg=ascii(body_line)):
                        approval_status.read_record(_sample_approval_record() + body_line, SHA)

        # End-to-end CLI refusal with --apply: never invokes `gh` when filler spoofing is present.
        with tempfile.TemporaryDirectory() as tmp:
            rec = os.path.join(tmp, "filler_self_approve.md")
            with open(rec, "w", encoding="utf-8", newline="") as fh:
                fh.write(_sample_approval_record(approved_by="Mak\u115fer Session"))
            called = []

            def fake_run(call):
                called.append(call)
                return subprocess.CompletedProcess(call, 0)

            with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()) as err:
                code = approval_status.main(
                    ["--repo", "o/r", "--commit", SHA, "--record", rec, "--apply"],
                    run=fake_run,
                    who=("", True),
                )
            self.assertEqual(code, 2)
            self.assertEqual(called, [])
            self.assertIn("made the change", err.getvalue())

        # Negative control: distinct approver with normal spaces passes with --apply.
        with tempfile.TemporaryDirectory() as tmp:
            rec = os.path.join(tmp, "distinct.md")
            with open(rec, "w", encoding="utf-8", newline="") as fh:
                fh.write(_sample_approval_record())
            called = []

            def fake_run(call):
                called.append(call)
                return subprocess.CompletedProcess(call, 0)

            with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
                code = approval_status.main(
                    ["--repo", "o/r", "--commit", SHA, "--record", rec, "--apply"],
                    run=fake_run,
                    who=("", True),
                )
            self.assertEqual(code, 0)
            self.assertEqual(len(called), 1)


if __name__ == "__main__":
    unittest.main()
