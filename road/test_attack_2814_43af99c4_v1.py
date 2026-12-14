"""Adversarial witness for PR #2814 (head 43af99c4): RUN --mount CSV LazyQuotes bypass.

BuildKit parses `RUN --mount=<spec>` options using Go's `encoding/csv` with
`FieldsPerRecord = -1` and `LazyQuotes = true`
(`moby/buildkit/frontend/dockerfile/instructions/commands_runmount.go`).

Under Go's `encoding/csv` (`LazyQuotes = true`), a bare `"` followed by a non-comma
character inside a quoted CSV field is preserved as a literal character and the
quoted field continues until `",` (or end-of-line). By contrast, Python's
`csv.reader` defaults to `strict=False`, where a `"` followed by a non-comma
character immediately exits quoted mode so the next `,` splits the field early
and the subsequent `"` opens a new quoted field that swallows `,from=alpine:3.20`
without raising `csv.Error`.

Result: `road/dependencies.py:_mount_from_refs` misses the unpinned external
image in `from=alpine:3.20` and `check_locks()` returns `("ok", ...)`.

Standard library only; runs on Python 3.12 and Python 3.14.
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
ALPINE_PINNED = f"alpine:3.20@sha256:{DIGEST_C}"


class RunMountCsvLazyQuotesBypassWitness(unittest.TestCase):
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

    def test_unpinned_run_mount_from_hidden_by_non_strict_csv_quote_desync_must_fail(self):
        base = f"FROM {NODE_PINNED} AS console\nFROM {PYTHON_PINNED}\n"
        # In Go encoding/csv with LazyQuotes=true (BuildKit commands_runmount.go), each mount spec
        # below yields a top-level `from=alpine:3.20` field. Python csv.reader (strict=False)
        # desynchronizes quotes and swallows `,from=alpine:3.20` inside a quoted field.
        bypass_lines = (
            'RUN --mount=type=cache,"id=a"b"c,",from=alpine:3.20,target=/mnt ls\n',
            'RUN --mount="target=/tmp/a"b"c,",from=alpine:3.20 ls\n',
            'RUN --mount=type=cache,"id=a"b,",from=alpine:3.20,target=/mnt/c"d ls\n',
            'ONBUILD RUN --mount=type=cache,"id=a"b"c,",from=alpine:3.20,target=/mnt ls\n',
        )
        for line in bypass_lines:
            with self.subTest(line=line):
                tree = self._write_lock_tree(base + line)
                verdict, detail = dependencies.check_locks(tree)
                self.assertEqual(
                    verdict,
                    "FAIL",
                    f"unpinned RUN --mount from=alpine:3.20 bypassed check_locks(): {detail}",
                )

    def test_external_images_rejects_or_extracts_lazyquotes_desync_mount_ref(self):
        base = f"FROM {PYTHON_PINNED}\n"
        dockerfile = base + 'RUN --mount=type=cache,"id=a"b"c,",from=alpine:3.20,target=/mnt ls\n'
        try:
            images = dependencies.external_images(dockerfile)
        except ValueError:
            return  # fail-closed refusal satisfies the invariant
        self.assertIn(
            "alpine:3.20",
            images,
            f"external_images() silently dropped unpinned mount ref; got {images!r}",
        )

    def test_negative_control_well_formed_pinned_and_stage_mounts_still_pass(self):
        base = f"FROM {NODE_PINNED} AS console\nFROM {PYTHON_PINNED}\n"
        valid_lines = (
            f"RUN --mount=type=cache,id=pkg-cache,from={ALPINE_PINNED},target=/mnt ls\n",
            "RUN --mount=type=bind,from=console,source=/web,target=/mnt ls\n",
            'RUN --mount=type=cache,target="/tmp/a b",from=console ls\n',
        )
        for line in valid_lines:
            with self.subTest(line=line):
                tree = self._write_lock_tree(base + line)
                verdict, detail = dependencies.check_locks(tree)
                self.assertEqual(verdict, "ok", detail)


if __name__ == "__main__":
    unittest.main()
