"""Adversarial attack witnesses for PR #2735 (head 509d9034) — Reviewer V1.

Fictional data only. Standard library only; runs on Python 3.12 and Python 3.14.
"""
import contextlib
import io
import os
import sys
import tempfile
import types
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

import approval_status  # noqa: E402
import dependencies  # noqa: E402

SHA = "a" * 40
MAIN_SHA = "b" * 40
TREE_SHA = "c" * 40
DIGEST_A = "a" * 64
DIGEST_B = "b" * 64
PYTHON_PINNED = f"python:3.14-slim@sha256:{DIGEST_A}"
BLANK_FILLERS = ("\u115f", "\u1160", "\u3164", "\uffa0", "\u2800")


def _approval_record(**overrides):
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


class Attack2735ApprovalBlankFillerTests(unittest.TestCase):
    """Finding 1: _BLANK_FILLERS asymmetry in road/approval_status.py enables exact-name
    self-approval and duplicate APPROVAL:/header injection."""

    def test_midword_blank_fillers_cannot_bypass_self_approval_or_spoof_maker_display(self):
        for ch in BLANK_FILLERS:
            with self.subTest(role="maker_multiword", ch=ascii(ch)):
                rec = _approval_record(approved_by=f"Mak{ch}er Session (Model B)")
                with self.assertRaises(ValueError):
                    approval_status.read_record(rec, SHA)
            with self.subTest(role="maker_singleword", ch=ascii(ch)):
                rec = _approval_record(made_by="SessionAlpha", approved_by=f"Session{ch}Alpha (Model B)")
                with self.assertRaises(ValueError):
                    approval_status.read_record(rec, SHA)
            with self.subTest(role="attacker", ch=ascii(ch)):
                rec = _approval_record(approved_by=f"Rev{ch}iewer Session")
                with self.assertRaises(ValueError):
                    approval_status.read_record(rec, SHA)
            with self.subTest(role="orchestrator", ch=ascii(ch)):
                rec = _approval_record(approved_by=f"Orch{ch}estrator Session")
                with self.assertRaises(ValueError):
                    approval_status.read_record(rec, SHA)

    def test_cli_refuses_midword_ignorable_filler_self_approval_without_posting(self):
        with tempfile.TemporaryDirectory() as tmp:
            rec_path = os.path.join(tmp, "self_approve.md")
            with open(rec_path, "w", encoding="utf-8", newline="") as fh:
                fh.write(_approval_record(approved_by="Mak\u115fer Session (Model B)"))
            calls = []

            def fake_run(call):
                calls.append(call)
                return types.SimpleNamespace(returncode=0, stdout="", stderr="")

            with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
                code = approval_status.main(
                    ["--repo", "o/r", "--commit", SHA, "--record", rec_path, "--apply"],
                    run=fake_run,
                    who=("", True),
                )
            self.assertEqual(code, 2)
            self.assertEqual(calls, [])

    def test_midword_blank_fillers_cannot_bypass_duplicate_approval_or_header_guards(self):
        for ch in BLANK_FILLERS:
            for label, extra in (
                ("midword APPROVAL", f"APPRO{ch}VAL: REFUSED\n"),
                ("midword Made by", f"Ma{ch}de by: Other Session\n"),
                ("pre-colon Made by", f"Made by{ch}: Other Session\n"),
                ("pre-colon Approved by", f"Approved by{ch}: Other Session\n"),
            ):
                with self.subTest(label=label, ch=ascii(ch)):
                    with self.assertRaises(ValueError):
                        approval_status.read_record(_approval_record() + extra, SHA)


class Attack2735DockerfileUnicodeWhitespaceTests(unittest.TestCase):
    """Finding 2: Narrowing line trimming to ASCII _HWS in road/dependencies.py regresses
    main's FROM continuation guard and bypasses FROM/COPY/RUN/ONBUILD digest checks."""

    def _write_tree(self, dockerfile_text):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        root = tmp.name
        os.makedirs(os.path.join(root, "road"), exist_ok=True)
        os.makedirs(os.path.join(root, "packages", "spine", "tests"), exist_ok=True)
        with open(os.path.join(root, "road", "requirements.txt"), "w", encoding="utf-8") as fh:
            fh.write(
                "--require-hashes\n"
                "--only-binary=:all:\n"
                f"fictional-pkg==1.0.0 --hash=sha256:{DIGEST_A}\n"
            )
        with open(os.path.join(root, "packages", "spine", "tests", "db_util.py"), "w", encoding="utf-8") as fh:
            fh.write(f'IMAGE = "postgres:17@sha256:{DIGEST_B}"\n')
        with open(os.path.join(root, "Dockerfile"), "w", encoding="utf-8") as fh:
            fh.write(dockerfile_text)
        return root

    def test_unicode_space_blank_and_comment_lines_in_continuations_cannot_hide_unpinned_images(self):
        base = f"FROM {PYTHON_PINNED}\n"
        cases = (
            ("FROM NBSP blank continuation (main regression)", base + "FR\\\n\u00a0\nOM alpine:3.20\n"),
            ("FROM ideographic-space blank continuation (main regression)", base + "FR\\\n\u3000\nOM alpine:3.20\n"),
            ("FROM NEL blank continuation (main regression)", base + "FR\\\n\u0085\nOM alpine:3.20\n"),
            ("FROM NBSP comment continuation (main regression)", base + "FR\\\n\u00a0# comment\nOM alpine:3.20\n"),
            ("COPY NBSP blank continuation", base + "COPY \\\n\u00a0\n--from=alpine:3.20 /bin/sh /tmp/sh\n"),
            ("COPY NBSP comment continuation", base + "COPY \\\n\u00a0# comment\n--from=alpine:3.20 /bin/sh /tmp/sh\n"),
            ("RUN NBSP blank continuation", base + "RUN \\\n\u00a0\n--mount=type=bind,from=alpine:3.20,target=/mnt ls\n"),
        )
        for label, dockerfile in cases:
            with self.subTest(label=label):
                tree = self._write_tree(dockerfile)
                self.assertEqual(dependencies.check_locks(tree)[0], "FAIL")

    def test_leading_unicode_whitespace_cannot_hide_unpinned_from_copy_run_or_onbuild(self):
        base = f"FROM {PYTHON_PINNED}\n"
        cases = (
            ("NBSP leading FROM", base + "\u00a0FROM alpine:3.20\n"),
            ("ideographic leading FROM", base + "\u3000FROM alpine:3.20\n"),
            ("NEL leading FROM", base + "\u0085FROM alpine:3.20\n"),
            ("NBSP leading COPY --from", base + "\u00a0COPY --from=alpine:3.20 /bin/sh /tmp/sh\n"),
            ("NBSP leading RUN --mount", base + "\u00a0RUN --mount=type=bind,from=alpine:3.20,target=/mnt ls\n"),
            ("NBSP leading ONBUILD COPY", base + "\u00a0ONBUILD COPY --from=alpine:3.20 /bin/sh /tmp/sh\n"),
        )
        for label, dockerfile in cases:
            with self.subTest(label=label):
                tree = self._write_tree(dockerfile)
                self.assertEqual(dependencies.check_locks(tree)[0], "FAIL")


if __name__ == "__main__":
    unittest.main()
