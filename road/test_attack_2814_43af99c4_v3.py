"""Adversarial witness for PR #2814 (head 43af99c455a183bab8593d3d5d7ecacc6bd406a6, V3).

Demonstrates a fail-open BuildKit parser differential in road/dependencies.py:_mount_from_refs():
csv.reader([raw]) and csv.reader([fields[0]]) run with Python's default strict=False instead of
strict=True. Under Go encoding/csv with LazyQuotes=true (used by BuildKit's RUN --mount parser),
a bare double quote inside a quoted CSV field stays inside that quoted field until `",` closes it;
under Python csv.reader(strict=False), the bare quote silently exits quoted mode without raising
csv.Error, splitting the field early so the closing `"` opens a new quoted field that swallows
`,from=alpine:3.20,...` as key `,from`. Both dependencies.external_images() and
dependencies.check_locks() then miss the unpinned external image and return ("ok", ...).

Standard library only; runs on Python 3.12 and Python 3.14.
"""
import os
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
if HERE not in sys.path:
    sys.path.insert(0, HERE)

import dependencies  # noqa: E402

DIGEST_A = "a" * 64
DIGEST_B = "b" * 64
NODE_PINNED = f"node:26-slim@sha256:{DIGEST_B}"
PYTHON_PINNED = f"python:3.14-slim@sha256:{DIGEST_A}"
BASE_STAGES = f"FROM {NODE_PINNED} AS console\nFROM {PYTHON_PINNED}\n"


class RunMountCsvQuoteDesyncAttackTests(unittest.TestCase):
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

    def test_lazy_quoted_mount_field_must_not_bypass_check_locks(self):
        """Unpinned external images in lazy-quoted BuildKit RUN --mount specs must fail check_locks."""
        cases = (
            (
                "cache_mount_lazy_quote_id",
                'RUN --mount=type=cache,"id=a"b"c,",from=alpine:3.20,target=/mnt ls\n',
            ),
            (
                "bind_mount_lazy_quote_target",
                'RUN --mount=type=bind,"target=/tmp/a"b"c,",from=alpine:3.20,source=/ ls\n',
            ),
            (
                "onbuild_run_mount_lazy_quote",
                'ONBUILD RUN --mount=type=cache,"id=a"b"c,",from=alpine:3.20,target=/mnt ls\n',
            ),
            (
                "outer_quoted_mount_second_csv_pass",
                'RUN --mount="type=cache,""id=a""b""c,"",from=alpine:3.20,target=/mnt" ls\n',
            ),
            (
                "three_quote_mount_with_shell_quote",
                'RUN --mount=type=bind,"target=/tmp/a"b,",from=alpine:3.20,source=/ echo \'"\'\n',
            ),
        )
        for label, line in cases:
            with self.subTest(case=label):
                tree = self._write_lock_tree(BASE_STAGES + line)
                verdict, detail = dependencies.check_locks(tree)
                self.assertEqual(
                    verdict,
                    "FAIL",
                    f"{label} bypassed check_locks with verdict={verdict!r} ({detail})",
                )

    def test_valid_quoted_local_stage_mounts_still_pass(self):
        """Negative control: valid local-stage mounts and the repository Dockerfile stay green."""
        for label, line in (
            ("plain_stage_bind", "RUN --mount=type=bind,from=console,source=/web,target=/mnt ls\n"),
            ("quoted_type_and_stage", 'RUN --mount="type=bind",from="console",target=/mnt ls\n'),
        ):
            with self.subTest(case=label):
                tree = self._write_lock_tree(BASE_STAGES + line)
                verdict, detail = dependencies.check_locks(tree)
                self.assertEqual(verdict, "ok", f"{label} unexpectedly failed: {detail}")
        verdict, detail = dependencies.check_locks(ROOT)
        self.assertEqual(verdict, "ok", detail)


if __name__ == "__main__":
    unittest.main()
