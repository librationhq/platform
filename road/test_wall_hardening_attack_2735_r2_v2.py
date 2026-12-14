"""Adversarial witness tests for PR #2735 Round 2 (head 893192876916f9a1aed970aba13ce60c48b3b67b).

Covers two blocking defects in road/dependencies.py:
1. Parser-directive regex uses Unicode re.I without re.ASCII, allowing non-ASCII lookalikes
   (# e\u017fcape=, # \u017fyntax=, # chec\u212a=) that Docker/BuildKit treat as ordinary comments
   (ending directive scanning) to keep the directive loop open so a subsequent `# escape=` (backtick)
   switches road/dependencies.py's escape token while BuildKit keeps backslash, completely bypassing
   SHA-256 digest pinning on backslash-continued FROM, COPY --from=, RUN --mount=...from=, and ONBUILD.
2. _leading_options() advances by `i += 1` instead of `i = j` after scanning a quoted horizontal
   whitespace run, causing deterministic quadratic O(N^2) rescanning.

Standard library only; fictional data only; runs on Python 3.12 and Python 3.14.
"""
import os
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

import dependencies  # noqa: E402

DIGEST_A = "a" * 64
DIGEST_B = "b" * 64
DIGEST_C = "c" * 64
PYTHON_PINNED = f"python:3.14-slim@sha256:{DIGEST_A}"
NODE_PINNED = f"node:26-slim@sha256:{DIGEST_B}"


class _CountingStr(str):
    """Deterministic index-lookup counter for verifying O(N) option scanning without wall-clock timing."""

    def __new__(cls, value):
        obj = super().__new__(cls, value)
        obj.lookups = 0
        return obj

    def __getitem__(self, index):
        self.lookups += 1
        return super().__getitem__(index)


class WallHardeningAttack2735R2V2Tests(unittest.TestCase):
    def _write_lock_tree(self, dockerfile_text):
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

    def test_non_ascii_directive_lookalike_cannot_desync_escape_and_bypass_pinning(self):
        """Non-ASCII re.I lookalikes (U+017F long-s, U+212A Kelvin sign) end BuildKit's ASCII directive header;
        a following backtick escape directive is a comment in BuildKit (escape stays backslash) and must not blind dependency locks."""
        bypass_cases = {
            "long-s escape + FROM continuation": (
                "# e\u017fcape=x\n"
                "# escape=`\n"
                f"FROM {PYTHON_PINNED}\n"
                "FR\\\n"
                "OM alpine:3.20\n"
            ),
            "long-s syntax + FROM continuation": (
                "# \u017fyntax=x\n"
                "# escape=`\n"
                f"FROM {PYTHON_PINNED}\n"
                "FR\\\n"
                "OM alpine:3.20\n"
            ),
            "kelvin check + FROM continuation": (
                "# chec\u212a=error=true\n"
                "# escape=`\n"
                f"FROM {PYTHON_PINNED}\n"
                "FR\\\n"
                "OM alpine:3.20\n"
            ),
            "long-s escape + COPY --from continuation": (
                "# e\u017fcape=x\n"
                "# escape=`\n"
                f"FROM {PYTHON_PINNED}\n"
                "COPY \\\n"
                "  --from=alpine:3.20 /bin/sh /tmp/sh\n"
            ),
            "long-s syntax + COPY --from continuation": (
                "# \u017fyntax=x\n"
                "# escape=`\n"
                f"FROM {PYTHON_PINNED}\n"
                "COPY \\\n"
                "  --from=alpine:3.20 /bin/sh /tmp/sh\n"
            ),
            "kelvin check + COPY --from continuation": (
                "# chec\u212a=error=true\n"
                "# escape=`\n"
                f"FROM {PYTHON_PINNED}\n"
                "COPY \\\n"
                "  --from=alpine:3.20 /bin/sh /tmp/sh\n"
            ),
            "long-s escape + RUN --mount from continuation": (
                "# e\u017fcape=x\n"
                "# escape=`\n"
                f"FROM {PYTHON_PINNED}\n"
                "RUN \\\n"
                "  --mount=type=bind,from=alpine:3.20,target=/mnt ls\n"
            ),
            "long-s escape + ONBUILD COPY --from continuation": (
                "# e\u017fcape=x\n"
                "# escape=`\n"
                f"FROM {PYTHON_PINNED}\n"
                "ONBUILD COPY \\\n"
                "  --from=alpine:3.20 /bin/sh /tmp/sh\n"
            ),
            "long-s escape + ONBUILD RUN --mount continuation": (
                "# e\u017fcape=x\n"
                "# escape=`\n"
                f"FROM {PYTHON_PINNED}\n"
                "ONBUILD RUN \\\n"
                "  --mount=type=bind,from=alpine:3.20,target=/mnt ls\n"
            ),
        }
        for label, dockerfile in bypass_cases.items():
            with self.subTest(case=label):
                tree = self._write_lock_tree(dockerfile)
                verdict, detail = dependencies.check_locks(tree)
                self.assertEqual(
                    verdict,
                    "FAIL",
                    f"unpinned external image slipped past dependency locks ({label}): {detail}",
                )

        # Negative control: valid ASCII directives with backtick escape and pinned images still pass.
        valid_ascii = (
            f"# syntax=docker/dockerfile:1@sha256:{DIGEST_C}\n"
            "# check=error=true\n"
            "# escape=`\n"
            f"FROM {NODE_PINNED} AS console\n"
            f"FROM {PYTHON_PINNED}\n"
            "COPY `\n"
            "  --from=console /web/dist ./web/dist\n"
        )
        self.assertEqual(dependencies.check_locks(self._write_lock_tree(valid_ascii))[0], "ok")

    def test_leading_options_scans_quoted_whitespace_in_linear_time(self):
        """Scanning a quoted horizontal-whitespace run in _leading_options must advance past the run in O(N),
        not re-scan it quadratically at every index."""
        rest = _CountingStr('--mount="' + (" " * 500) + 'a" ls')
        options = dependencies._leading_options(rest)
        self.assertEqual(options, ['--mount="' + (" " * 500) + 'a"'])
        self.assertLessEqual(
            rest.lookups,
            8 * len(rest),
            f"_leading_options performed {rest.lookups} lookups for length {len(rest)} (quadratic rescan)",
        )


if __name__ == "__main__":
    unittest.main()
