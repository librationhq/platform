"""Positive, adversarial, and negative-control tests for section 9 road/dependencies.py hardening.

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

import clocks  # noqa: E402
import dependencies  # noqa: E402

DIGEST_A = "a" * 64
DIGEST_B = "b" * 64
DIGEST_C = "c" * 64
PYTHON_PINNED = f"python:3.14-slim@sha256:{DIGEST_A}"
NODE_PINNED = f"node:26-slim@sha256:{DIGEST_B}"
ALPINE_PINNED = f"alpine:3.20@sha256:{DIGEST_C}"

# All 19 non-ASCII Unicode whitespace runes recognized by Go's unicode.IsSpace.
GO_NON_ASCII_SPACES = (
    "\u0085",
    "\u00a0",
    "\u1680",
    "\u2000",
    "\u2001",
    "\u2002",
    "\u2003",
    "\u2004",
    "\u2005",
    "\u2006",
    "\u2007",
    "\u2008",
    "\u2009",
    "\u200a",
    "\u2028",
    "\u2029",
    "\u202f",
    "\u205f",
    "\u3000",
)


class DockerfileDependencyHardeningTests(unittest.TestCase):
    def _write_lock_tree(self, dockerfile_text):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        root = tmp.name
        os.makedirs(os.path.join(root, "road"), exist_ok=True)
        os.makedirs(os.path.join(root, "packages", "spine", "tests"), exist_ok=True)
        for lock_rel in dependencies.LOCKS:
            lock_path = os.path.join(root, lock_rel)
            os.makedirs(os.path.dirname(lock_path), exist_ok=True)
            with open(lock_path, "w", encoding="utf-8") as fh:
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

    def test_repo_dockerfile_passes_check_locks(self):
        verdict, detail = dependencies.check_locks(ROOT)
        self.assertEqual(verdict, "ok", detail)

    def test_syntax_directive_requires_sha256_digest(self):
        for bad in (
            f"# syntax=docker/dockerfile:1\nFROM {PYTHON_PINNED}\n",
            f"# SYNTAX = docker/dockerfile:1.7\nFROM {PYTHON_PINNED}\n",
            f"# syntax=\nFROM {PYTHON_PINNED}\n",
        ):
            with self.subTest(bad=bad):
                tree = self._write_lock_tree(bad)
                self.assertEqual(dependencies.check_locks(tree)[0], "FAIL")

        good_syntax = f"# syntax=docker/dockerfile:1@sha256:{DIGEST_C}\nFROM {PYTHON_PINNED}\n"
        self.assertEqual(dependencies.check_locks(self._write_lock_tree(good_syntax))[0], "ok")

        # Strict DetectSyntax defense: `# syntax=` after a blank line fails closed.
        comment_only = f"\n# syntax=docker/dockerfile:1\nFROM {PYTHON_PINNED}\n"
        self.assertEqual(dependencies.check_locks(self._write_lock_tree(comment_only))[0], "FAIL")

    def test_copy_from_enforces_digests_and_respects_defined_stages(self):
        base = f"FROM {NODE_PINNED} AS Console\nFROM {PYTHON_PINNED}\n"
        for bad_copy in (
            "COPY --from=alpine:3.20 /bin/sh /tmp/sh\n",
            'COPY --from="alpine:3.20" /bin/sh /tmp/sh\n',
            'COPY --chown="1000 1000" --from=alpine:3.20 /bin/sh /tmp/sh\n',
            "COPY --from=1 /app ./app\n",
            "COPY --from=2 /bin/sh /tmp/sh\n",
            "COPY --from=99 /bin/sh /tmp/sh\n",
            "COPY --from= /bin/sh /tmp/sh\n",
            "COPY --from /bin/sh /tmp/sh\n",
            "COPY --from=scratch /bin/sh /tmp/sh\n",
            "COPY \\\n  --from=alpine:3.20 /bin/sh /tmp/sh\n",
            f"COPY --from=$BASE@sha256:{DIGEST_C} /bin/sh /tmp/sh\n",
        ):
            with self.subTest(bad_copy=bad_copy):
                tree = self._write_lock_tree(base + bad_copy)
                self.assertEqual(dependencies.check_locks(tree)[0], "FAIL")

        for good_copy in (
            "COPY --from=console /web/dist ./web/dist\n",
            "COPY --from=CONSOLE /web/dist ./web/dist\n",
            "COPY --from=0 /web/dist ./web/dist\n",
            f"COPY --from={ALPINE_PINNED} /bin/sh /tmp/sh\n",
            "COPY packages/ ./packages/\n",
        ):
            with self.subTest(good_copy=good_copy):
                tree = self._write_lock_tree(base + good_copy)
                self.assertEqual(dependencies.check_locks(tree)[0], "ok")

    def test_run_mount_from_enforces_digests_and_respects_defined_stages(self):
        base = f"FROM {NODE_PINNED} AS Console\nFROM {PYTHON_PINNED}\n"
        for bad_run in (
            "RUN --mount=type=bind,from=alpine:3.20,source=/,target=/mnt ls\n",
            "RUN --mount=from=alpine:3.20,target=/mnt ls\n",
            "RUN --mount=type=cache,from=alpine:3.20,target=/var/cache ls\n",
            "RUN --mount=type=cache,target=/cache --mount=type=bind,from=alpine:3.20,target=/mnt ls\n",
            'RUN --mount="type=bind,from=alpine:3.20,target=/mnt" ls\n',
            'RUN --mount=type=bind,from="alpine:3.20",target=/mnt ls\n',
            "RUN --network=none --mount=type=bind,from=2,target=/mnt ls\n",
            "RUN --mount=type=bind,from=,target=/mnt ls\n",
            "RUN --mount= ls\n",
            "RUN --mount ls\n",
            'RUN --mount=type=bind,from=alpine:3.20,target=/mnt ["sh", "-c", "ls"]\n',
        ):
            with self.subTest(bad_run=bad_run):
                tree = self._write_lock_tree(base + bad_run)
                self.assertEqual(dependencies.check_locks(tree)[0], "FAIL")

        for good_run in (
            "RUN --mount=type=bind,from=console,source=/web,target=/mnt ls\n",
            "RUN --mount=type=bind,from=CONSOLE,source=/web,target=/mnt ls\n",
            "RUN --mount=type=bind,from=0,source=/web,target=/mnt ls\n",
            f"RUN --mount=type=bind,from={ALPINE_PINNED},source=/,target=/mnt ls\n",
            "RUN --mount=type=cache,target=/root/.cache pip install --version\n",
            'RUN echo "--mount=type=bind,from=alpine:3.20,target=/mnt"\n',
        ):
            with self.subTest(good_run=good_run):
                tree = self._write_lock_tree(base + good_run)
                self.assertEqual(dependencies.check_locks(tree)[0], "ok")

    def test_flag_quoting_whitespace_directives_and_onbuild(self):
        base = f"FROM {NODE_PINNED} AS console\nFROM {PYTHON_PINNED}\n"

        # Single-quote and ambiguous double-quote flag swallowing must fail closed.
        for bad_line in (
            "RUN --mount=type=cache,target=/tmp/a'b --mount=from=alpine:3.20,target=/mnt/c'd ls\n",
            "RUN --mount=type=cache,target=/tmp/a'b --mount=from=alpine:3.20,target=/mnt echo \\'\n",
            "COPY --exclude=a'b --from=alpine:3.20 /etc/os-release /tmp/a'b\n",
            'COPY --exclude=a"b --from=alpine:3.20 /etc/os-release /tmp/a"b\n',
            'RUN --mount=type=cache,target=/tmp/a"b --mount=from=alpine:3.20,target=/mnt/c"d ls\n',
            'RUN --mount="" ls\n',
        ):
            with self.subTest(flag_quote=bad_line):
                self.assertEqual(dependencies.check_locks(self._write_lock_tree(base + bad_line))[0], "FAIL")

        # BuildKit horizontal whitespace (\x0b, \x0c) in FROM, COPY, RUN, and continuations.
        for bad_line in (
            "COPY \x0c--from=alpine:3.20 /bin/sh /tmp/sh\n",
            "RUN \x0b--mount=type=bind,from=alpine:3.20,target=/mnt ls\n",
            "FROM\x0calpine:3.20\n",
            "COPY --link\x0c--from=alpine:3.20 /bin/sh /tmp/sh\n",
            "COPY \\\x0c\n--from=alpine:3.20 /bin/sh /tmp/sh\n",
            "RUN echo hi \\\x0c\nFROM alpine:3.20\n",
            "RUN echo hi \\\x0b\nCOPY --from=alpine:3.20 /bin/sh /tmp/sh\n",
        ):
            with self.subTest(hws=ascii(bad_line)):
                self.assertEqual(dependencies.check_locks(self._write_lock_tree(base + bad_line))[0], "FAIL")

        # Strict control-char ban: literal \x0b anywhere in a Dockerfile fails closed.
        fp_control = base + "RUN printf 'fictional\x0bCOPY --from=alpine:3.20 /a /b'\n"
        self.assertEqual(dependencies.check_locks(self._write_lock_tree(fp_control))[0], "FAIL")

        # Duplicate parser directives and invalid # escape= values must fail closed.
        for bad_dockerfile in (
            "# escape=\\\n# escape=`\n" + base + "COPY \\\n  --from=alpine:3.20 /bin/sh /tmp/sh\n",
            "# escape=\\\n# escape=`\n" + base + "RUN \\\n  --mount=type=bind,from=alpine:3.20,target=/mnt ls\n",
            "# escape=`\n# escape=\\\n" + base + "COPY `\n  --from=alpine:3.20 /bin/sh /tmp/sh\n",
            "# escape=x\n" + base,
            "# escape=\n" + base,
            f"# syntax=docker/dockerfile:1@sha256:{DIGEST_C}\n# syntax=docker/dockerfile:1@sha256:{DIGEST_C}\n" + base,
            "# check=error=true\n# check=error=false\n" + base,
        ):
            with self.subTest(dup_directive=ascii(bad_dockerfile[:40])):
                self.assertEqual(dependencies.check_locks(self._write_lock_tree(bad_dockerfile))[0], "FAIL")

        # Negative control: distinct directives (one of each) with valid values pass cleanly.
        distinct_directives = (
            f"# syntax=docker/dockerfile:1@sha256:{DIGEST_C}\n"
            "# escape=`\n"
            "# check=error=true\n"
            + base
            + "COPY `\n  --from=console /web/dist ./web/dist\n"
        )
        self.assertEqual(dependencies.check_locks(self._write_lock_tree(distinct_directives))[0], "ok")

        # Unknown, empty-value, or repeated directive prefixes before known directives must fail closed.
        for prefix in (
            "# foo=bar\n",
            "# custom=1\n",
            "# custom1=true\n",
            "# experimental=true\n",
            "# foo=\n",
            "# foo=1\n# foo=2\n",
            "# check=\n",
        ):
            with self.subTest(ambiguous_prefix=ascii(prefix)):
                self.assertEqual(
                    dependencies.check_locks(self._write_lock_tree(prefix + "# syntax=alpine:3.20\n" + base))[0],
                    "FAIL",
                )
                self.assertEqual(
                    dependencies.check_locks(
                        self._write_lock_tree(prefix + "# escape=`\n" + base + "COPY \\\n  --from=alpine:3.20 /a /b\n")
                    )[0],
                    "FAIL",
                )
                self.assertEqual(
                    dependencies.check_locks(
                        self._write_lock_tree(prefix + "# escape=`\n" + base + "COPY `\n  --from=console /a /b\n")
                    )[0],
                    "FAIL",
                )

        # Negative control: benign `# owner=team` comment at top with no known directive after it stays ok.
        self.assertEqual(dependencies.check_locks(self._write_lock_tree("# owner=team\n" + base))[0], "ok")

        # Indented parser directives and non-[ \t\f] ASCII directive whitespace must fail closed.
        for bad_directive_df in (
            " # escape=`\n" + base + "COPY \\\n  --from=alpine:3.20 /bin/sh /tmp/sh\n",
            "\t# escape=`\n" + base + "RUN \\\n  --mount=type=bind,from=alpine:3.20,target=/mnt ls\n",
            "\x0c# escape=`\n" + base + "COPY \\\n  --from=alpine:3.20 /bin/sh /tmp/sh\n",
            "#\x0bescape=`\n" + base,
            "#\x1cescape=`\n" + base,
            "#\x0bfoo=bar\n# escape=`\n" + base,
        ):
            with self.subTest(bad_directive=ascii(bad_directive_df[:36])):
                self.assertEqual(dependencies.check_locks(self._write_lock_tree(bad_directive_df))[0], "FAIL")

        # Unicode re.I lookalikes (U+017F long s, U+212A Kelvin K) are NOT parser directives or instructions.
        for lookalike_directive in (
            "# e\u017fcape=`\n" + base + "COPY \\\n  --from=alpine:3.20 /bin/sh /tmp/sh\n",
            "# e\u017fcape=`\n" + base + "RUN \\\n  --mount=type=bind,from=alpine:3.20,target=/mnt ls\n",
        ):
            with self.subTest(lookalike_escape=ascii(lookalike_directive[:36])):
                self.assertEqual(dependencies.check_locks(self._write_lock_tree(lookalike_directive))[0], "FAIL")

        for benign_lookalike in (
            "# \u017fyntax=not-a-directive\n" + base,
            "# chec\u212a=not-a-directive\n" + base,
        ):
            with self.subTest(benign_lookalike=ascii(benign_lookalike[:36])):
                self.assertEqual(dependencies.check_locks(self._write_lock_tree(benign_lookalike))[0], "ok")

        with self.assertRaises(ValueError):
            dependencies.external_images(base + "f\u017fom alpine:3.20\ncopy\u017f --from=alpine:3.20 /a /b\n")

        # ONBUILD is forbidden completely, and quoted/unpinned --mount options fail closed.
        onbuild_stage_base = f"FROM scratch AS alpine\nFROM {NODE_PINNED} AS console\nFROM {PYTHON_PINNED}\n"
        for bad_onbuild in (
            "ONBUILD COPY --from=alpine:3.20 /bin/sh /tmp/sh\n",
            "ONBUILD RUN --mount=type=bind,from=alpine:3.20,target=/mnt ls\n",
            "ONBUILD COPY --from=alpine /bin/sh /tmp/sh\n",
            "ONBUILD RUN --mount=type=bind,from=alpine,target=/mnt ls\n",
            "ONBUILD COPY --from=console /web/dist ./web/dist\n",
            "ONBUILD COPY --from=0 /web/dist ./web/dist\n",
            "ONBUILD ONBUILD COPY --from=alpine /bin/sh /tmp/sh\n",
            f"ONBUILD COPY --from={ALPINE_PINNED} /web/dist ./web/dist\n",
            f"ONBUILD RUN --mount=type=bind,from={ALPINE_PINNED},target=/mnt ls\n",
            'RUN --mount="type=bind",from="alpine:3.20" ls\n',
            'RUN --mount=type=bind,"from"=alpine:3.20,target=/mnt ls\n',
        ):
            with self.subTest(onbuild_bad=bad_onbuild):
                self.assertEqual(
                    dependencies.check_locks(self._write_lock_tree(onbuild_stage_base + bad_onbuild))[0],
                    "FAIL",
                )

        for good_onbuild in (
            'RUN --mount="type=bind",from="console" ls\n',
            'RUN --mount=type=cache,target="/tmp/a b" --mount=type=bind,from=console,target=/mnt ls\n',
        ):
            with self.subTest(onbuild_good=good_onbuild):
                self.assertEqual(
                    dependencies.check_locks(self._write_lock_tree(onbuild_stage_base + good_onbuild))[0],
                    "ok",
                )

    def test_all_19_non_ascii_go_spaces_rejected_across_all_dockerfile_forms(self):
        base = f"FROM {NODE_PINNED} AS console\nFROM {PYTHON_PINNED}\n"
        self.assertEqual(len(GO_NON_ASCII_SPACES), 19)
        for ws in GO_NON_ASCII_SPACES:
            forms = (
                f"{ws}# syntax=alpine:3.20\n" + base,
                f"#{ws}syntax=alpine:3.20\n" + base,
                f"#{ws}syntax=docker/dockerfile:1@sha256:{DIGEST_C}\n# escape=`\n" + base,
                f"#{ws}escape=`\n" + f"FR\\\nOM {PYTHON_PINNED}\n",
                base + f"FROM{ws}alpine:3.20\n",
                base + f"{ws}FROM alpine:3.20\n",
                base + f"COPY{ws}--from=alpine:3.20 /bin/sh /tmp/sh\n",
                base + f"RUN{ws}--mount=type=bind,from=alpine:3.20,target=/mnt ls\n",
                base + f"ONBUILD{ws}COPY --from=alpine:3.20 /bin/sh /tmp/sh\n",
                base + f"FR\\\n{ws}\nOM alpine:3.20\n",
                base + f"FR\\\n{ws}# comment\nOM alpine:3.20\n",
            )
            for idx, df in enumerate(forms):
                with self.subTest(ws=hex(ord(ws)), form=idx):
                    with self.assertRaisesRegex(ValueError, "ASCII whitespace"):
                        dependencies.external_images(df)

    def test_linear_time_scaling_on_quoted_options_and_continuation_whitespace(self):
        """Each text costs in proportion to its length, whole or in pieces, and little CPU (road/clocks.py)."""
        def option(n):
            text = '--flag="' + (" " * n) + 'x"'
            return lambda: self.assertEqual(dependencies._leading_options(text + " arg"), [text])

        def images(text):
            return lambda: self.assertEqual(dependencies.external_images(text), [PYTHON_PINNED])

        def refused(text):
            def call():
                with self.assertRaises(ValueError):
                    dependencies.external_images(text)
            return call

        run = f"FROM {PYTHON_PINNED}\nRUN echo \\"
        for name, size, work in (
            ("quoted option", 8000, option),
            ("continuation, then blanks and a word", 8000, lambda n: images(run + (" " * n) + "x\n")),
            ("continuation, then trailing tabs", 8000, lambda n: images(run + ("\t" * n) + "\n")),
            ("continuation, then vertical tabs", 8000, lambda n: refused(run + ("\x0b" * n) + "\n")),
            ("long directive", 20000, lambda n: images("# custom=x" + (" " * n) + f"y\nFROM {PYTHON_PINNED}\n")),
        ):
            with self.subTest(name):
                clocks.check_growth(self, work, size, name)

    def test_strict_csv_blocks_lazyquotes_desync_in_run_mount_r2(self):
        base = f"FROM {NODE_PINNED} AS console\nFROM {PYTHON_PINNED}\n"
        for bad_line in (
            'RUN --mount=type=cache,"id=a"b"c,",from=alpine:3.20,target=/mnt ls\n',
            'RUN --mount="target=/tmp/a"b"c,",from=alpine:3.20 ls\n',
            'RUN --mount=type=cache,"id=a"b,",from=alpine:3.20,target=/mnt/c"d ls\n',
            'ONBUILD RUN --mount=type=cache,"id=a"b"c,",from=alpine:3.20,target=/mnt ls\n',
            'RUN --mount="type=cache,""id=a""b""c,"",from=alpine:3.20" ls\n',
        ):
            with self.subTest(bad_line=bad_line):
                with self.assertRaises(ValueError):
                    dependencies.external_images(base + bad_line)
                self.assertEqual(
                    dependencies.check_locks(self._write_lock_tree(base + bad_line))[0],
                    "FAIL",
                )

        for good_line in (
            f"RUN --mount=type=cache,id=pkg-cache,from={ALPINE_PINNED},target=/mnt ls\n",
            "RUN --mount=type=bind,from=console,source=/web,target=/mnt ls\n",
            'RUN --mount=type=cache,target="/tmp/a b",from=console ls\n',
        ):
            with self.subTest(good_line=good_line):
                self.assertEqual(
                    dependencies.check_locks(self._write_lock_tree(base + good_line))[0],
                    "ok",
                )

    def test_quoted_mount_value_rejects_embedded_comma_smuggling(self):
        base = f"FROM {NODE_PINNED} AS console\nFROM {PYTHON_PINNED}\n"
        for mount_spec in (
            'type=cache,id="a,from=alpine:3.20,target=/tmp/b"',
            'type=cache,target=/mnt,id="a,from=alpine:3.20,id=b"',
            'type=bind,target="/tmp/a,from=alpine:3.20,source=/etc"',
        ):
            run_line = f"RUN --mount={mount_spec} ls\n"
            with self.subTest(mount_spec=mount_spec):
                with self.assertRaisesRegex(ValueError, "unrecognized Dockerfile --mount option"):
                    dependencies._parse_csv_fields(mount_spec)
                with self.assertRaisesRegex(ValueError, "unrecognized Dockerfile --mount option"):
                    dependencies._mount_from_sources(mount_spec)
                with self.assertRaisesRegex(ValueError, "unrecognized Dockerfile --mount option"):
                    dependencies.external_images(base + run_line)
                self.assertEqual(
                    dependencies.check_locks(self._write_lock_tree(base + run_line))[0],
                    "FAIL",
                )

        # Comma-free quoted values remain valid.
        for good_spec, expected_sources in (
            ('type=bind,from="console",target="/tmp/a b"', ["console"]),
            ('type=cache,target="/tmp/a b",from=console', ["console"]),
        ):
            with self.subTest(good_spec=good_spec):
                self.assertEqual(dependencies._mount_from_sources(good_spec), expected_sources)
                self.assertEqual(
                    dependencies.check_locks(self._write_lock_tree(base + f"RUN --mount={good_spec} ls\n"))[0],
                    "ok",
                )


if __name__ == "__main__":
    unittest.main()
