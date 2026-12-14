"""Adversarial attack witnesses for PR #2735 R2 (head 893192876916f9a1aed970aba13ce60c48b3b67b).

Covers three blocking defects on fictional data (standard library only; Python 3.12 and 3.14):
1. road/dependencies.py:128-147 — an unknown BuildKit parser directive (`# custom=1`) before
   `# syntax=` or `# escape=` terminates the directive loop early, allowing unpinned frontends
   and unpinned backtick-continued `COPY --from=` / `RUN --mount=from=` references to pass
   `dependencies.check_locks()` as `ok`.
2. road/dependencies.py:130 — leading horizontal whitespace before `# escape=`` switches
   `external_images()` to backtick continuations while BuildKit treats indented lines as ordinary
   comments and keeps backslash continuations, allowing unpinned `COPY \\` / `RUN \\` references
   to pass `dependencies.check_locks()` as `ok`.
3. road/approval_status.py:58-75 — `_strip_invisibles(..., strip_cc=True)` deletes whitespace
   `Cc` control characters (`\\x0b`, `\\x0c`, `\\x0d`, `\\x1c`–`\\x1f`, `\\x85`) before `.split()`
   instead of folding them as blanks, regressing `main` so a multi-word maker, orchestrator, or
   attacker can self-approve via `road/approval_status.py`.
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
import dependencies  # noqa: E402

SHA = "a" * 40
MAIN_SHA = "b" * 40
TREE_SHA = "c" * 40
DIGEST_A = "a" * 64
DIGEST_B = "b" * 64
DIGEST_C = "c" * 64
PYTHON_PINNED = f"python:3.14-slim@sha256:{DIGEST_A}"
NODE_PINNED = f"node:26-slim@sha256:{DIGEST_B}"


def _sample_record(**overrides):
    fields = {
        "header": "APPROVAL: GRANTED",
        "commit": SHA,
        "approved_by": "Approver Session (Model B)",
        "made_by": "Maker Session",
        "attacked_by": "Reviewer Session",
        "orchestrated_by": "Buildout Side-Kick",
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


class DependenciesDirectiveBypassWitness(unittest.TestCase):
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

    def test_unknown_parser_directive_cannot_blind_syntax_or_escape_enforcement(self):
        base = f"FROM {NODE_PINNED} AS console\nFROM {PYTHON_PINNED}\n"
        bypasses = {
            "unknown directive before unpinned syntax": (
                "# custom=1\n"
                "# syntax=fictional.example/frontend:latest\n"
                + base
            ),
            "check + unknown directive before unpinned syntax": (
                "# check=error=true\n"
                "# custom=1\n"
                "# syntax=fictional.example/frontend:latest\n"
                + base
            ),
            "unknown directive before escape=` and backtick-continued COPY --from": (
                "# experimental=true\n"
                "# escape=`\n"
                + base
                + "COPY `\n"
                "  --from=alpine:3.20 /bin/sh /tmp/sh\n"
            ),
            "unknown directive before escape=` and backtick-continued RUN --mount": (
                "# custom=1\n"
                "# escape=`\n"
                + base
                + "RUN `\n"
                "  --mount=type=bind,from=alpine:3.20,target=/mnt ls\n"
            ),
        }
        for label, df in bypasses.items():
            with self.subTest(case=label):
                verdict, detail = dependencies.check_locks(self._write_tree(df))
                self.assertEqual(verdict, "FAIL", f"{label} bypassed check_locks: {detail}")

        good = (
            f"# syntax=fictional.example/frontend:1@sha256:{DIGEST_C}\n"
            "# escape=`\n"
            "# check=error=true\n"
            + base
            + "COPY `\n"
            "  --from=console /web/dist ./web/dist\n"
        )
        self.assertEqual(dependencies.check_locks(self._write_tree(good))[0], "ok")

    def test_indented_escape_directive_cannot_blind_backslash_continuations(self):
        base = f"FROM {NODE_PINNED} AS console\nFROM {PYTHON_PINNED}\n"
        bypasses = {
            "space-indented # escape=` before backslash-continued COPY --from": (
                " # escape=`\n"
                + base
                + "COPY \\\n"
                "  --from=alpine:3.20 /bin/sh /tmp/sh\n"
            ),
            "tab-indented # escape=` before backslash-continued RUN --mount": (
                "\t# escape=`\n"
                + base
                + "RUN \\\n"
                "  --mount=type=bind,from=alpine:3.20,target=/mnt ls\n"
            ),
            "formfeed-indented # escape=` before backslash-continued COPY --from": (
                "\x0c# escape=`\n"
                + base
                + "COPY \\\n"
                "  --from=alpine:3.20 /bin/sh /tmp/sh\n"
            ),
        }
        for label, df in bypasses.items():
            with self.subTest(case=label):
                verdict, detail = dependencies.check_locks(self._write_tree(df))
                self.assertEqual(verdict, "FAIL", f"{label} bypassed check_locks: {detail}")

        good = (
            "# escape=`\n"
            + base
            + "COPY `\n"
            "  --from=console /web/dist ./web/dist\n"
        )
        self.assertEqual(dependencies.check_locks(self._write_tree(good))[0], "ok")


class ApprovalStatusWhitespaceCcRegressionWitness(unittest.TestCase):
    CLI_WS_CC = ("\x0b", "\x0c", "\x1c", "\x1d", "\x1e", "\x1f", "\x85")
    ROLE_CASES = (
        ("made_by", "Maker", "Session"),
        ("orchestrated_by", "Buildout", "Side-Kick"),
        ("attacked_by", "Reviewer", "Session"),
    )

    def test_whitespace_cc_controls_cannot_bypass_read_record_role_separation(self):
        for role, left, right in self.ROLE_CASES:
            for ch in (*self.CLI_WS_CC, "\r"):
                record = _sample_record(approved_by=f"{left}{ch}{right} (Model B)")
                with self.subTest(role=role, char=repr(ch)):
                    with self.assertRaises(ValueError):
                        approval_status.read_record(record, SHA)

        self.assertEqual(approval_status.read_record(_sample_record(), SHA), ("GRANTED", "Approver Session"))

    def test_whitespace_cc_controls_cannot_bypass_cli_role_separation(self):
        # All 7 non-CR whitespace Cc controls survive universal-newline open() in the CLI.
        with tempfile.TemporaryDirectory() as tmp:
            rec_path = os.path.join(tmp, "record.md")
            for role, left, right in self.ROLE_CASES:
                for ch in self.CLI_WS_CC:
                    record = _sample_record(approved_by=f"{left}{ch}{right} (Model B)")
                    with self.subTest(role=role, char=repr(ch)):
                        with open(rec_path, "w", encoding="utf-8") as fh:
                            fh.write(record)
                        done = subprocess.run(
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
                                rec_path,
                            ],
                            capture_output=True,
                            text=True,
                        )
                        self.assertEqual(
                            done.returncode,
                            2,
                            f"CLI accepted self-approval for {role} with {ch!r}: {done.stdout}",
                        )
                        self.assertNotIn("gh api", done.stdout)

            # Negative control: genuinely distinct approver passes cleanly through the CLI.
            with open(rec_path, "w", encoding="utf-8") as fh:
                fh.write(_sample_record())
            done = subprocess.run(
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
                    rec_path,
                ],
                capture_output=True,
                text=True,
            )
            self.assertEqual(done.returncode, 0, done.stderr)


if __name__ == "__main__":
    unittest.main()
