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

    def test_r2_c0_c1_controls_mixed_fillers_extended_blanks_d146_and_headers(self):
        def assert_apply_refused(record_text, label):
            with tempfile.TemporaryDirectory() as tmp:
                rec = os.path.join(tmp, "rec.md")
                with open(rec, "w", encoding="utf-8", newline="") as fh:
                    fh.write(record_text)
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
                self.assertEqual(code, 2, f"expected refusal for {label}")
                self.assertEqual(called, [], f"must not invoke gh for {label}")

        # [P0-1] All 8 C0/C1 whitespace controls mid-word in roles, APPROVAL:, and duplicate headers.
        for ctrl in ("\x0b", "\x0c", "\r", "\x1c", "\x1d", "\x1e", "\x1f", "\x85"):
            with self.subTest(p0_1_ctrl=ascii(ctrl)):
                assert_apply_refused(
                    _sample_approval_record(made_by="Buildout", approved_by=f"Build{ctrl}out"),
                    f"single-word role {ascii(ctrl)}",
                )
                assert_apply_refused(
                    _sample_approval_record(made_by="Maker Session", approved_by=f"Mak{ctrl}er Session"),
                    f"multi-word role {ascii(ctrl)}",
                )
                assert_apply_refused(
                    _sample_approval_record() + f"APPRO{ctrl}VAL: REFUSED\n",
                    f"body APPROVAL {ascii(ctrl)}",
                )
                assert_apply_refused(
                    _sample_approval_record() + f"Ma{ctrl}de by: Forged\n",
                    f"body Made by {ascii(ctrl)}",
                )

        # [P0-2] Mixed blank fillers (mid-word + between-words) defeating global True/False toggles.
        for label, record in {
            "mixed braille vs maker": _sample_approval_record(approved_by="Mak\u2800er\u2800Session"),
            "mixed hangul+braille vs maker": _sample_approval_record(approved_by="Mak\u115fer\u2800Session"),
            "mixed filler vs orchestrator": _sample_approval_record(approved_by="Orch\u115festrator\u2800Session"),
            "mixed filler vs attacker": _sample_approval_record(approved_by="Rev\u115fiewer\u2800Session"),
            "mixed body Made by": _sample_approval_record() + "Ma\u115fde\u2800by: Forged\n",
            "mixed body Approved by": _sample_approval_record() + "Ap\u115fproved\u2800by: Forged\n",
            "mixed body Commit approved": _sample_approval_record() + f"Com\u115fmit\u2800approved: {SHA}\n",
            "mixed body Attacked by": _sample_approval_record() + "At\u115ftacked\u2800by: Forged\n",
            "mixed body Orchestrated by": _sample_approval_record() + "Orch\u115festrated\u2800by: Forged\n",
        }.items():
            with self.subTest(p0_2=label):
                assert_apply_refused(record, label)

        # [P1-1] Extended Unicode blank fillers & invisible selectors.
        for ch in ("\U00013440", "\U00013441", "\U00013442", "\U00016fe4", "\U0001bc9d", "\U0001d159", "\ufffc"):
            with self.subTest(p1_1_ch=ascii(ch)):
                assert_apply_refused(_sample_approval_record(approved_by=f"{ch} (Model B)"), f"empty approver {ascii(ch)}")
                assert_apply_refused(_sample_approval_record(integration=ch), f"empty integration {ascii(ch)}")
                assert_apply_refused(_sample_approval_record(approved_by=f"Mak{ch}er Session"), f"self-approval {ascii(ch)}")
                assert_apply_refused(_sample_approval_record() + f"APPRO{ch}VAL: REFUSED\n", f"body APPROVAL {ascii(ch)}")

        # [P1-2] Unicode §3.13 D146 compatibility caseless matching (NFKD before casefold).
        for made, approved in (
            ("Session \u1fb7", "Session \u0391\u0342\u0345"),
            ("Session \u1fb7", "Session \u1fbc\u0342"),
            ("Session \u1fc7", "Session \u0397\u0342\u0345"),
            ("Session \u1ff7", "Session \u03a9\u0342\u0345"),
        ):
            with self.subTest(p1_2=(ascii(made), ascii(approved))):
                self.assertEqual(approval_status.name_of(made), approval_status.name_of(approved))
                assert_apply_refused(_sample_approval_record(made_by=made, approved_by=approved), f"D146 {ascii(approved)}")

        # [P2-1] Embedded line-breaks/controls in headers 0..6 and U+1C89 Python 3.12/3.14 parity.
        for label, record in {
            "cr in Commit approved": _sample_approval_record(commit=f"\r{SHA}"),
            "us before APPROVAL header": _sample_approval_record(header="\x1fAPPROVAL: GRANTED"),
            "cr in Approved by": _sample_approval_record(approved_by="Fake\rApprover Session"),
            "u2028 in Integration": _sample_approval_record(integration=f"main {MAIN_SHA}\u2028second line"),
            "u2029 in Integration": _sample_approval_record(integration=f"main {MAIN_SHA}\u2029second line"),
            "u1c89 only approver (3.12/3.14 parity)": _sample_approval_record(approved_by="\u1c89 (Model B)"),
            "u1c89 self-approval (3.12/3.14 parity)": _sample_approval_record(approved_by="Mak\u1c89er Session"),
        }.items():
            with self.subTest(p2_1=label):
                assert_apply_refused(record, label)

    def test_r3_py312_314_nfkd_parity_repo_traversal_and_markdown_narrow_space_approval(self):
        def run_apply(record_text, *, repo="o/r"):
            with tempfile.TemporaryDirectory() as tmp:
                rec = os.path.join(tmp, "rec.md")
                with open(rec, "w", encoding="utf-8", newline="") as fh:
                    fh.write(record_text)
                called = []

                def fake_run(call):
                    called.append(call)
                    return subprocess.CompletedProcess(call, 0)

                with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
                    code = approval_status.main(
                        ["--repo", repo, "--commit", SHA, "--record", rec, "--apply"],
                        run=fake_run,
                        who=("", True),
                    )
                return code, called

        # Finding 1: _ASSIGNED_AFTER_15 codepoints with NFKD decompositions (U+1CCD6..U+1CCF9, U+105C9, U+105E4)
        # must be stripped BEFORE NFKD so Python 3.12 and Python 3.14 behave identically.
        for ch in ("\U0001ccd6", "\U0001ccf9", "\U000105c9", "\U000105e4"):
            with self.subTest(r3_f1_ch=ascii(ch)):
                for label, rec in (
                    ("self-approval", _sample_approval_record(approved_by=f"Mak{ch}er Session")),
                    ("body APPROVAL", _sample_approval_record() + f"APPRO{ch}VAL: REFUSED\n"),
                    ("sole approver", _sample_approval_record(approved_by=f"{ch} (Model B)")),
                    ("sole integration", _sample_approval_record(integration=ch)),
                ):
                    code, called = run_apply(rec)
                    self.assertEqual((code, called), (2, []), f"expected refusal for {label} {ascii(ch)}")

        # Finding 2: --repo must reject path traversal and non-ASCII Unicode letters while accepting ASCII OWNER/NAME.
        good = _sample_approval_record() + "Checked all gates and approval_status.py cleanly.\n"
        for bad_repo in ("owner/..", "../repo", "owner/.", "./repo", "../..", "ä/repo", "owner/räpo", "/repo", "owner/", "a/b/c"):
            with self.subTest(bad_repo=bad_repo):
                code, called = run_apply(good, repo=bad_repo)
                self.assertEqual((code, called), (2, []), f"expected refusal for --repo {bad_repo!r}")
        for ok_repo in ("librationhq/platform", "o.1/r_2-3"):
            with self.subTest(ok_repo=ok_repo):
                code, called = run_apply(good, repo=ok_repo)
                self.assertEqual(code, 0, f"expected acceptance for --repo {ok_repo!r}")
                self.assertEqual(len(called), 1)

        # Finding 3: Global APPROVAL: guard refuses narrow/non-ASCII whitespace and Markdown delimiter splits.
        for label, body_line in {
            "bold + hair space": "**APPRO\u200aVAL:** REFUSED\n",
            "list + hair space": "- APPRO\u200aVAL: REFUSED\n",
            "heading + thin space": "# APPRO\u2009VAL: REFUSED\n",
            "code span + narrow nbsp": "`APPRO\u202fVAL:` REFUSED\n",
            "prose + braille + nbsp": "Note: AP\u2800PRO\u00a0VAL: REFUSED\n",
            "bold before colon": "**APPROVAL**: REFUSED\n",
            "split bold inside word": "**APPRO**VAL: REFUSED\n",
            "code span before colon": "`APPROVAL`: REFUSED\n",
            "commonmark escaped colon": "APPROVAL\\: REFUSED\n",
            "commonmark bold + escaped colon": "**APPROVAL**\\: REFUSED\n",
            "commonmark split bold + escaped colon": "**APPRO**VAL\\: REFUSED\n",
            "commonmark code span + escaped colon": "`APPROVAL`\\: REFUSED\n",
            "commonmark bold + hair space + escaped colon": "**APPRO\u200aVAL**\\: REFUSED\n",
        }.items():
            with self.subTest(r3_f3=label):
                code, called = run_apply(_sample_approval_record() + body_line)
                self.assertEqual((code, called), (2, []), f"expected refusal for {label}")

        # Display/role split-brain identity forgery & header unassigned-portable refusal.
        for label, rec in {
            "display forgery vs Buildout": _sample_approval_record(
                made_by="Buildout",
                approved_by="B\U0001ccea\U0001ccde\U0001cce1\U0001ccd9\U0001cce4\U0001ccea\U0001cce9 (Model B)",
            ),
            "display forgery vs Session A": _sample_approval_record(
                made_by="Session A",
                approved_by="Session \U0001ccd6 (Model B)",
            ),
            "display forgery vs Reviewer 2": _sample_approval_record(
                attacked_by="Reviewer 2",
                approved_by="Reviewer \U0001ccf2 (Model B)",
            ),
            "unassigned portable in header": _sample_approval_record(
                approved_by="Valid\U0001ccd6Name (Model B)",
            ),
        }.items():
            with self.subTest(display_forgery=label):
                code, called = run_apply(rec)
                self.assertEqual((code, called), (2, []), f"expected refusal for {label}")

    def test_v2_r2_body_unassigned_iota_display_and_commonmark_html_entities_links(self):
        import time

        def run_apply(record_text):
            with tempfile.TemporaryDirectory() as tmp:
                rec = os.path.join(tmp, "rec.md")
                with open(rec, "w", encoding="utf-8", newline="") as fh:
                    fh.write(record_text)
                called = []

                def fake_run(call):
                    called.append(call)
                    return subprocess.CompletedProcess(call, 0)

                with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
                    code = approval_status.main(
                        ["--repo", "librationhq/platform", "--commit", SHA, "--record", rec, "--apply"],
                        run=fake_run,
                        who=("", True),
                    )
                return code, called

        # [P1] Outlined Latin / unassigned-portable Unicode anywhere in record body refused identically on Py 3.12 & 3.14.
        outlined_approval = "\U0001ccd6\U0001cce5\U0001cce5\U0001cce7\U0001cce4\U0001cceb\U0001ccd6\U0001cce1"
        for label, body_line in {
            "full outlined APPROVAL body": f"{outlined_approval}: REFUSED\n",
            "partial outlined APPROVAL body": "\U0001ccd6PPROVAL: REFUSED\n",
            "bold partial outlined APPROVAL body": "**\U0001ccd6PPROVAL:** REFUSED\n",
            "body-only unassigned char": "Note with \U0001ccd6.\n",
        }.items():
            with self.subTest(v2_r2_p1=label):
                self.assertEqual(run_apply(_sample_approval_record() + body_line), (2, []), label)

        # [P2-2] Visually blank combining iota subscript U+0345 / U+037A rejected in display and all 4 roles.
        for ch in ("\u0345", "\u037a"):
            for field in ("approved_by", "made_by", "attacked_by", "orchestrated_by"):
                with self.subTest(v2_r2_iota=(ascii(ch), field)):
                    val = f"{ch} (Model B)" if field == "approved_by" else ch
                    self.assertEqual(run_apply(_sample_approval_record(**{field: val})), (2, []))

        # [P2-3] CommonMark HTML character references, inline HTML tags/comments, and Markdown links splitting APPROVAL:.
        for label, body_line in {
            "numeric entity colon": "APPROVAL&#58; REFUSED\n",
            "named entity colon": "APPROVAL&colon; REFUSED\n",
            "bold html tag": "<b>APPROVAL</b>: REFUSED\n",
            "html comment split": "APPRO<!-- -->VAL: REFUSED\n",
            "markdown link": "[APPROVAL](https://example.com): REFUSED\n",
            "combined html + comment + link + hair space + entity": "[<b>APPRO<!-- x -->\u200aVAL</b>](https://example.com)&#58; REFUSED\n",
        }.items():
            with self.subTest(v2_r2_cm=label):
                self.assertEqual(run_apply(_sample_approval_record() + body_line), (2, []), label)

        # Negative controls: legitimate Markdown link, angle brackets, and strict O(N) performance on unclosed delimiters.
        legit = (
            _sample_approval_record()
            + "Reviewed [PR #2930](https://example.com) with a < b and c > d.\n"
            + "Checked all gates and approval_status.py cleanly.\n"
        )
        code, called = run_apply(legit)
        self.assertEqual(code, 0)
        self.assertEqual(len(called), 1)

        adversarial = _sample_approval_record() + ("<!--" * 10000) + "\n" + ("<a" * 10000) + "\n" + ("[a" * 10000) + "\n"
        t0 = time.monotonic()
        code_adv, called_adv = run_apply(adversarial)
        elapsed = time.monotonic() - t0
        self.assertEqual(code_adv, 0)
        self.assertEqual(len(called_adv), 1)
        self.assertLess(elapsed, 5.0, f"O(N) check took {elapsed:.3f}s")

    def test_v2_r3_commonmark_blinding_smuggling_and_linear_bounds(self):
        import time

        def run_apply(record_text):
            with tempfile.TemporaryDirectory() as tmp:
                rec = os.path.join(tmp, "rec.md")
                with open(rec, "w", encoding="utf-8", newline="") as fh:
                    fh.write(record_text)
                called = []

                def fake_run(call):
                    called.append(call)
                    return subprocess.CompletedProcess(call, 0)

                with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
                    code = approval_status.main(
                        ["--repo", "librationhq/platform", "--commit", SHA, "--record", rec, "--apply"],
                        run=fake_run,
                        who=("", True),
                    )
                return code, called

        # Finding 1: Input-controlled blinding of the rendered guard must never hide a second visible APPROVAL:.
        blinding_vectors = {
            "code span comment wrapping entity": "`<!--` APPROVAL&#58; REFUSED `-->`\n",
            "code span comment wrapping html": "`<!--` <b>APPROVAL</b>: REFUSED `-->`\n",
            "code span comment wrapping link": "`<!--` [APPROVAL](https://example.com): REFUSED `-->`\n",
            "escaped comment wrapping entity": "&lt;!-- APPROVAL&#58; REFUSED --&gt;\n",
            "escaped comment wrapping html": "&lt;!-- <b>APPROVAL</b>: REFUSED --&gt;\n",
            "escaped open tag wrapping html": "&lt;b <b>APPROVAL</b>: REFUSED &gt;\n",
            "invalid numeric attr tag wrapping html": "<y 1 <b>APPROVAL</b>: REFUSED >\n",
            "shortest comment before later comment": "<!--> <b>APPROVAL</b>: REFUSED <!-- note -->\n",
            "shortest comment wrapping link": "<!--> [APPROVAL](https://example.com): REFUSED <!-- note -->\n",
            "fenced code block comment": "```\n<!--\n```\n<b>APPROVAL</b>: REFUSED\n```\n-->\n```\n",
            "blank line unclosed inline comment": "See <!--\n\n<b>APPROVAL</b>: REFUSED\n\n-->\n",
            "gfm tagfilter script attr": '<script title="<b>APPROVAL</b>: REFUSED">\n',
            "line-start shortest comment with html": "<!--><b>APPROVAL</b>: REFUSED\n",
            "ref def trailing non-title words": "[APPROVAL]: https://example.com\n\n[APPROVAL]: REFUSED extra words\n",
        }
        for label, body in blinding_vectors.items():
            with self.subTest(blinding=label):
                self.assertEqual(run_apply(_sample_approval_record() + body), (2, []), label)

        # Finding 2: Standard CommonMark reference links, balanced/titled/multiline inline links,
        # multiline/quoted-'<' HTML tags, and shortest HTML comments.
        smuggling_vectors = {
            "full reference link": "[APPROVAL][ref]: REFUSED\n\n[ref]: https://example.com\n",
            "collapsed reference link": "[APPROVAL][]: REFUSED\n\n[APPROVAL]: https://example.com\n",
            "shortcut reference link": "See [APPROVAL]: REFUSED\n\n[APPROVAL]: https://example.com\n",
            "multiline ref def": "[APPROVAL][r]: REFUSED\n\n[R]:\n  https://example.com\n  \"t\"\n",
            "inline link balanced parens": "[APPROVAL](https://en.wikipedia.org/wiki/Foo_(bar)): REFUSED\n",
            "inline link titled parens": '[APPROVAL](https://example.com "note (1)"): REFUSED\n',
            "inline link newline destination": "[APPROVAL](\nhttps://example.com): REFUSED\n",
            "inline link angle-bracket dest": "[APPROVAL](<https://example.com/a b>): REFUSED\n",
            "image alt text": "![APPROVAL](https://example.com/x.png): REFUSED\n",
            "nested html in link with entity": "[<b>APPROVAL</b>](https://example.com)&#58; REFUSED\n",
            "html closing tag newline": "<b>APPROVAL</b\n>: REFUSED\n",
            "html open tag newline": "APPRO<b\n>VAL</b>: REFUSED\n",
            "html quoted lt attribute": 'APPRO<span title="a<b">VAL</span>: REFUSED\n',
            "shortest html comment 5": "APPRO<!-->VAL: REFUSED\n",
            "shortest html comment 6": "APPRO<!--->VAL: REFUSED\n",
        }
        for label, body in smuggling_vectors.items():
            with self.subTest(smuggling=label):
                self.assertEqual(run_apply(_sample_approval_record() + body), (2, []), label)

        # Negative controls: legitimate Markdown records must remain accepted.
        legit_cases = {
            "balanced paren link and code spans": (
                "Checked [APPROVAL.md](https://en.wikipedia.org/wiki/Foo_(bar)) and `road/approval_status.py`.\n"
                "Delimiters `<!--` and `-->` inside code spans are prose.\n"
            ),
            "reference link definitions": (
                "See [doc][ref] and [approval](https://example.com) guide.\n\n"
                "[ref]: https://example.com/doc\n"
                "[approval]: https://example.com/unused\n"
            ),
            "html comments and tags without approval": (
                "<!-- reviewed on main -->\n"
                '<b>Verified</b>: <span title="a<b">all checks green</span>.\n'
            ),
        }
        for label, body in legit_cases.items():
            with self.subTest(negative_control=label):
                code, called = run_apply(_sample_approval_record() + body)
                self.assertEqual((code, len(called)), (0, 1), label)

        # Strict O(N) performance on crafted adversarial inputs.
        crafted = (
            _sample_approval_record()
            + ("<!--" * 20000) + "\n\n"
            + ('<a b="<a " ' * 5000) + "1>\n\n"
            + ("[" * 20000) + "\n\n"
            + ("`a " * 10000) + "\n\n"
            + ("(" * 20000) + "\n"
        )
        t0 = time.monotonic()
        code_c, called_c = run_apply(crafted)
        elapsed_c = time.monotonic() - t0
        self.assertEqual((code_c, len(called_c)), (0, 1))
        self.assertLess(elapsed_c, 5.0, f"crafted O(N) took {elapsed_c:.3f}s")

    def test_v3_backtick_escape_inline_link_block_blinding_and_non_blinding_view(self):
        import time

        def run_apply(record_text):
            with tempfile.TemporaryDirectory() as tmp:
                rec = os.path.join(tmp, "rec.md")
                with open(rec, "w", encoding="utf-8", newline="") as fh:
                    fh.write(record_text)
                called = []

                def fake_run(call):
                    called.append(call)
                    return subprocess.CompletedProcess(call, 0)

                with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
                    code = approval_status.main(
                        ["--repo", "librationhq/platform", "--commit", SHA, "--record", rec, "--apply"],
                        run=fake_run,
                        who=("", True),
                    )
                return code, called

        # [P0-1] Backslash-escaped multi-backtick runs must never raise KeyError.
        for label, prose in {
            "escaped double backtick": "Note: \\`` hello\n",
            "escaped triple backtick": "Note: \\``` hello\n",
            "escaped backtick opening code span": "Note: \\`` code ` end\n",
            "code span ending with backslash": "Note: `foo \\` bar\n",
        }.items():
            with self.subTest(p0_1=label):
                code, called = run_apply(_sample_approval_record() + prose)
                self.assertEqual((code, len(called)), (0, 1), label)

        # [P0-2] Inline link/image titles and bare destinations must never blind visible APPROVAL: REFUSED.
        inline_blinding = {
            "double-quoted link title comment": (
                '[see](https://example.com "<!--") <b>APPROVAL</b>: REFUSED [end](https://example.com "-->")\n'
            ),
            "single-quoted link title comment": (
                "[see](https://example.com '<!--') <b>APPROVAL</b>: REFUSED [end](https://example.com '-->')\n"
            ),
            "parenthesized link title comment": (
                "[see](https://example.com (<!--)) <b>APPROVAL</b>: REFUSED [end](https://example.com (-->))\n"
            ),
            "link title processing instruction": (
                '[see](https://example.com "<?") <b>APPROVAL</b>: REFUSED [end](https://example.com "?>")\n'
            ),
            "link title cdata": (
                '[see](https://example.com "<![CDATA[") <b>APPROVAL</b>: REFUSED [end](https://example.com "]]>")\n'
            ),
            "image title comment": (
                '![x](https://example.com/a.png "<!--") <b>APPROVAL</b>: REFUSED ![y](https://example.com/b.png "-->")\n'
            ),
            "bare destination comment": (
                "[a](https://example.com/<!--) <b>APPROVAL</b>: REFUSED [b](https://example.com/-->)\n"
            ),
            "link title wrapping linked html approval": (
                '[a](https://example.com "<!--") [<b>APPROVAL</b>](https://example.com): REFUSED '
                '[b](https://example.com "-->")\n'
            ),
            "span attribute title wrapping html approval": (
                '<span title="<b>APPROVAL</b>: REFUSED">\n'
            ),
        }
        for label, body in inline_blinding.items():
            with self.subTest(p0_2=label):
                self.assertEqual(run_apply(_sample_approval_record() + body), (2, []), label)

        # [P0-3] §4.4 indented code, §4.7 ref-def titles, and §5.1/§5.2 container-nested fences must never blind.
        block_blinding = {
            "4-space indented code block": "    <!--\n<b>APPROVAL</b>: REFUSED\n    -->\n",
            "tab indented code block": "\t<!--\n<b>APPROVAL</b>: REFUSED\n\t-->\n",
            "link ref def title comment": (
                '[a]: https://example.com "<!--"\n<b>APPROVAL</b>: REFUSED\n[b]: https://example.com "-->"\n'
            ),
            "blockquote-nested fence": (
                "> ```\n> <!--\n> ```\n<b>APPROVAL</b>: REFUSED\n> ```\n> -->\n> ```\n"
            ),
            "list-nested fence": (
                "- ```\n  <!--\n  ```\n<b>APPROVAL</b>: REFUSED\n- ```\n  -->\n  ```\n"
            ),
        }
        for label, body in block_blinding.items():
            with self.subTest(p0_3=label):
                self.assertEqual(run_apply(_sample_approval_record() + body), (2, []), label)

        # Compound blinding + comment/PI/CDATA splitting vectors (must all be refused).
        compound_blinding = {
            "script attr comment + comment split": '<script title="<!--"> APPRO<!-- -->VAL: REFUSED <script title="-->">\n',
            "style attr comment + comment split": '<style title="<!--"> APPRO<!-- -->VAL: REFUSED <style title="-->">\n',
            "title attr comment + comment split": '<title data-x="<!--"> APPRO<!-- -->VAL: REFUSED <title data-y="-->">\n',
            "pre block comment + comment split": "<pre>\n<!--\n</pre>\nAPPRO<!-- -->VAL: REFUSED\n",
            "gfm table comment + comment split": "| <!-- |\n| --- |\n| APPRO<!-- -->VAL: REFUSED |\n",
            "script attr pi + pi split": '<script title="<?"> APPRO<?x?>VAL: REFUSED\n',
            "script attr cdata + cdata split": '<script title="<![CDATA["> APPRO<![CDATA[]]>VAL: REFUSED\n',
            "autolink comment + comment split": "<https://example.com/<!--x> APPRO<!-- -->VAL: REFUSED <https://example.com/-->\n",
            "script attr bold approval": '<script title="**APPRO**VAL: REFUSED">\n',
            "angle dest comment + comment split": "[a](<https://example.com/<!--x>) APPRO<!-- -->VAL: REFUSED\n",
        }
        for label, body in compound_blinding.items():
            with self.subTest(compound=label):
                self.assertEqual(run_apply(_sample_approval_record() + body), (2, []), label)

        # Strict O(N log N) performance on unclosed link titles, destinations, and nested comments.
        crafted_v3 = (
            _sample_approval_record()
            + ('[a](u "x ' * 5000) + "\n\n"
            + ("[a](u 'x " * 5000) + "\n\n"
            + ("[a](<u " * 5000) + "\n\n"
            + ("<!--" * 20000) + "-->\n"
        )
        t0 = time.monotonic()
        code_v3, called_v3 = run_apply(crafted_v3)
        elapsed_v3 = time.monotonic() - t0
        self.assertEqual((code_v3, len(called_v3)), (0, 1))
        self.assertLess(elapsed_v3, 5.0, f"v3 crafted O(N log N) took {elapsed_v3:.3f}s")

    def test_v3_r2_double_blinding_all_35_vectors_and_linear_scaling(self):
        import time
        import unicodedata

        def run_apply(record_text):
            with tempfile.TemporaryDirectory() as tmp:
                rec = os.path.join(tmp, "rec.md")
                with open(rec, "w", encoding="utf-8", newline="") as fh:
                    fh.write(record_text)
                called = []

                def fake_run(call):
                    called.append(call)
                    return subprocess.CompletedProcess(call, 0)

                with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
                    code = approval_status.main(
                        ["--repo", "librationhq/platform", "--commit", SHA, "--record", rec, "--apply"],
                        run=fake_run,
                        who=("", True),
                    )
                return code, called

        # [P0-1] All 35 combinations (5 block wrappers x 7 splitters), including pure-Markdown zero-HTML.
        wrappers = {
            "blockquote indented code": lambda p: f">     <!--\n> {p}\n> `-->`\n",
            "unordered list indented code": lambda p: f"-     <!--\n  {p}\n  `-->`\n",
            "ordered list indented code": lambda p: f"1.     <!--\n   {p}\n   `-->`\n",
            "mid-paragraph fake ref def": lambda p: f"Review note:\n[x]: https://example.com '\n{p}\n'\n",
            "blockquote type-2 html non-lazy": lambda p: f"> <!--\n{p}\n`-->`\n",
        }
        splitters = {
            "pure md link url approval": "[APPRO](https://example.com/approval)VAL: REFUSED",
            "pure md link title approval": '[APPRO](https://example.com/x "approval")VAL: REFUSED',
            "html span lt attr": 'APPRO<span title="a<b"></span>VAL: REFUSED',
            "html span approval attr": 'APPRO<span title="approval"></span>VAL: REFUSED',
            "html comment lt": "APPRO<!-- < -->VAL: REFUSED",
            "html comment approval": "APPRO<!-- approval -->VAL: REFUSED",
            "html pi lt": "APPRO<? < ?>VAL: REFUSED",
        }
        for wname, wrap in wrappers.items():
            for sname, payload in splitters.items():
                with self.subTest(wrapper=wname, splitter=sname):
                    self.assertEqual(run_apply(_sample_approval_record() + wrap(payload)), (2, []))

        # [P0-2] Linear scaling witness: nested `](u \'` ending in `approval')` and nested brackets with ref_defs.
        k = 8000
        dos_body = ("[" * k) + "](u '" + ("](u \\'" * (k - 1)) + "approval')\n"
        t0 = time.monotonic()
        code_dos, called_dos = run_apply(_sample_approval_record() + dos_body)
        elapsed_dos = time.monotonic() - t0
        self.assertEqual((code_dos, len(called_dos)), (0, 1))
        self.assertLess(elapsed_dos, 1.0, f"k=8000 linear scaling took {elapsed_dos:.3f}s")

        nested_brackets = "[ref]: https://example.com\n\n" + ("[" * k) + ("]" * k) + "\n"
        t0 = time.monotonic()
        code_nb, called_nb = run_apply(_sample_approval_record() + nested_brackets)
        elapsed_nb = time.monotonic() - t0
        self.assertEqual((code_nb, len(called_nb)), (0, 1))
        self.assertLess(elapsed_nb, 1.0, f"k=8000 nested brackets took {elapsed_nb:.3f}s")

        # Bit-exact ASCII fast-path equivalence for all 128 ASCII code points.
        for cp in range(128):
            ch = chr(cp)
            self.assertEqual(
                approval_status._fold_d146(ch),
                unicodedata.normalize("NFKC", unicodedata.normalize("NFKD", ch.casefold())),
            )
            for sc in (False, True):
                for fas in (False, True):
                    self.assertEqual(
                        approval_status._strip_invisibles(ch, strip_cc=sc, fillers_as_space=fas),
                        approval_status._strip_invisibles_unicode(ch, strip_cc=sc, fillers_as_space=fas),
                    )

    def test_v3_r3_container_stack_and_multiline_splitters(self):
        import time

        def run_apply(record_text):
            with tempfile.TemporaryDirectory() as tmp:
                rec = os.path.join(tmp, "rec.md")
                with open(rec, "w", encoding="utf-8", newline="") as fh:
                    fh.write(record_text)
                called = []

                def fake_run(call):
                    called.append(call)
                    return subprocess.CompletedProcess(call, 0)

                with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
                    code = approval_status.main(
                        ["--repo", "librationhq/platform", "--commit", SHA, "--record", rec, "--apply"],
                        run=fake_run,
                        who=("", True),
                    )
                return code, called

        def prefix_lines(text, pfx):
            return "\n".join(pfx + ln for ln in text.split("\n"))

        blinders = {
            "dash list fence": lambda p: f"- ```\n\n{p}\n",
            "star list fence": lambda p: f"* ```\n\n{p}\n",
            "plus list fence": lambda p: f"+ ```\n\n{p}\n",
            "ordered list fence": lambda p: f"1. ```\n\n{p}\n",
            "tab list fence": lambda p: f"-\t```\n\n{p}\n",
            "double-space ordered fence": lambda p: f"1.  ```\n\n{p}\n",
            "dash list html comment": lambda p: f"- <!--\n\n{p}\n`-->`\n",
            "nested 2-level quote fence": lambda p: f"> > ```\n>\n{prefix_lines(p, '> ')}\n",
            "nested 3-level quote fence": lambda p: f"> > > ```\n> >\n{prefix_lines(p, '> > ')}\n",
            "list inside quote fence": lambda p: f"> - ```\n>\n{prefix_lines(p, '> ')}\n",
            "quote indented code comment": lambda p: f">     <!--\n{prefix_lines(p, '> ')}\n> `-->`\n",
            "tab list indented code comment": lambda p: f"-\t    <!--\n{prefix_lines(p, '  ')}\n  `-->`\n",
        }
        splitters = {
            "2-line pure md link ltgt": '[APPRO](https://example.com\n"<>")VAL: REFUSED',
            "2-line pure md link approval": '[APPRO](https://example.com\n"approval")VAL: REFUSED',
            "2-line html comment lt": "APPRO<!-- <\n-->VAL: REFUSED",
            "2-line html comment approval": "APPRO<!-- approval\n-->VAL: REFUSED",
            "2-line html span ltgt": 'APPRO<span\ntitle="<>"></span>VAL: REFUSED',
            "2-line html span approval": 'APPRO<span\ntitle="approval"></span>VAL: REFUSED',
            "2-line html pi lt": "APPRO<? <\n?>VAL: REFUSED",
        }
        for bname, wrap in blinders.items():
            for sname, payload in splitters.items():
                with self.subTest(blinder=bname, splitter=sname):
                    self.assertEqual(run_apply(_sample_approval_record() + wrap(payload)), (2, []))

        # Negative controls: blockquote prose and reference link definitions remain accepted.
        legit_q = (
            _sample_approval_record()
            + "> Verified [doc][ref] and [approval](https://example.com) cleanly.\n>\n"
            + "[ref]: https://example.com/doc\n"
            + "[approval]: https://example.com/unused\n"
        )
        self.assertEqual(run_apply(legit_q)[0], 0)

        # Linear scaling across k=1000..4000 on nested link DoS witness.
        for k in (1000, 4000):
            dos = ("[" * k) + "](u '" + ("](u \\'" * (k - 1)) + "approval')\n"
            t0 = time.monotonic()
            code, called = run_apply(_sample_approval_record() + dos)
            dt = time.monotonic() - t0
            self.assertEqual((code, len(called)), (0, 1))
            self.assertLess(dt, 0.5, f"k={k} took {dt:.3f}s")


if __name__ == "__main__":
    unittest.main()
