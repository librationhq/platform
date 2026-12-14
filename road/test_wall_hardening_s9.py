"""Positive, adversarial, and negative-control tests for section 9 road/ hardening batch A.

Standard library only; runs on Python 3.12 and Python 3.14.
"""
import contextlib
import importlib.machinery
import importlib.util
import io
import json
import os
import sys
import tempfile
import time
import unittest
from unittest.mock import patch

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
if HERE not in sys.path:
    sys.path.insert(0, HERE)

import approval_status  # noqa: E402
import attack_status  # noqa: E402
import codeowners  # noqa: E402
import dependencies  # noqa: E402
import tier  # noqa: E402


def _load_check_fast():
    path = os.path.join(HERE, "check-fast")
    loader = importlib.machinery.SourceFileLoader("check_fast_s9", path)
    spec = importlib.util.spec_from_loader("check_fast_s9", loader)
    module = importlib.util.module_from_spec(spec)
    loader.exec_module(module)
    return module


fast = _load_check_fast()
MAP = tier.load_map()
SHA = "a" * 40
MAIN_SHA = "b" * 40
TREE_SHA = "c" * 40
DIGEST_A = "a" * 64
DIGEST_B = "b" * 64
DIGEST_C = "c" * 64
PYTHON_PINNED = f"python:3.14-slim@sha256:{DIGEST_A}"
NODE_PINNED = f"node:26-slim@sha256:{DIGEST_B}"
ALPINE_PINNED = f"alpine:3.20@sha256:{DIGEST_C}"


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


class Item1UnicodePathHardeningTests(unittest.TestCase):
    def test_require_writable_refuses_folded_empty_dot_dotdot_and_nfkd_slash_segments(self):
        hostile = [
            "\u200b",
            ".\u200b",
            "\ufe52",
            ".\u200b.",
            "\ufe52\ufe52",
            ".\u200b/APPROVAL.md",
            "\u200b/APPROVAL.md",
            "docs/.\u200b./APPROVAL.md",
            "docs/.\u200b./.\u200b./APPROVAL.md",
            "packages/spine/.\u200b./.\u200b./road/tier.py",
            ".\u200b/REVIEW.md",
            ".\u200b/PRODUCT_RULINGS.md",
            ".\u200b /APPROVAL.md",
            ".\u200b/../APPROVAL.md",
            "road\uff0ftier.py",
            ".\uff0fAPPROVAL.md",
            "briefs\uff0fguide.md",
            "notes/item\u2100file.md",
            "notes/item\u2101file.md",
            "notes/item\u2105file.md",
            "notes/item\u2106file.md",
            "notes/.git\u200b/config",
            "notes/GIT~1/config",
        ]
        for path in hostile:
            with self.subTest(path=ascii(path)):
                with self.assertRaises(tier.UnwritablePathError) as ctx:
                    tier.require_writable(path)
                self.assertNotIn(path, str(ctx.exception))
                computed = tier.compute([("A", path)], MAP)
                self.assertTrue(computed["needs"]["suite"])
                self.assertTrue(computed["needs"]["attack"])
                self.assertTrue(computed["needs"]["founder"])
                self.assertNotIn(path, json.dumps(computed, ensure_ascii=False))

    def test_require_writable_negative_controls_allow_ordinary_and_normalized_paths(self):
        for path in (
            "docs/guide.md",
            "packages/spine/walk.py",
            "./APPROVAL.md",
            "road//tier.py",
            "web/../docs/note.md",
            "notes/Re\u0301sume\u0301.md",
            "",
            "../outside",
        ):
            with self.subTest(path=ascii(path)):
                tier.require_writable(path)

    def test_through_and_measure_preserve_wall_classes_after_folded_renormalization(self):
        cases = [
            (".\u200b/APPROVAL.md", "WALL-LAW", "founder"),
            ("\u200b/APPROVAL.md", "WALL-LAW", "founder"),
            ("docs/.\u200b./APPROVAL.md", "WALL-LAW", "founder"),
            ("docs/.\u200b./.\u200b./APPROVAL.md", "WALL-LAW", "founder"),
            (".\uff0fAPPROVAL.md", "WALL-LAW", "founder"),
            (".\u200b/REVIEW.md", "WALL-RULE", "founder"),
            (".\u200b/PRODUCT_RULINGS.md", "WALL-WORDS", "approval"),
            ("packages/spine/.\u200b./.\u200b./road/tier.py", "WALL-RULE", "founder"),
            ("road\uff0ftier.py", "WALL-RULE", "founder"),
            ("road.\uff0ftier.py", "WALL-RULE", "founder"),
            ("APPROVAL.md/.\u200b./notes.md", "WALL-LAW", "founder"),
            ("road/.\u200b./notes.md", "WALL-RULE", "founder"),
            (".\u200b/road", "WALL-RULE", "founder"),
        ]
        for path, expected_class, expected_need in cases:
            with self.subTest(path=ascii(path)):
                rules = tier._through(path, MAP)
                self.assertIn(expected_class, [r["class"] for r in rules])
                # Defense-in-depth: even if require_writable were bypassed, measure() must keep the wall class.
                with patch.object(tier, "require_writable", return_value=None):
                    klass, _rule, needs = tier.measure(path, MAP)
                self.assertEqual(klass, expected_class)
                self.assertIn(expected_need, needs)

    def test_twins_catches_nfkd_slash_and_dot_folded_collisions_without_decoy_masking(self):
        decoy_case = tier.twins(["briefs/guide.md", "briefs/Guide.md", "briefs\uff0fguide.md"])
        self.assertEqual(decoy_case, [["briefs/Guide.md", "briefs/guide.md", "briefs\uff0fguide.md"]])

        dot_case = tier.twins(["APPROVAL.md", ".\u200b/APPROVAL.md"])
        self.assertEqual(dot_case, [[".\u200b/APPROVAL.md", "APPROVAL.md"]])

        parent_dotdot_case = tier.twins(["APPROVAL.md", "docs/.\u200b./APPROVAL.md"])
        self.assertEqual(parent_dotdot_case, [["APPROVAL.md", "docs/.\u200b./APPROVAL.md"]])

        slash_case = tier.twins(["road/tier.py", "road\uff0ftier.py"])
        self.assertEqual(slash_case, [["road/tier.py", "road\uff0ftier.py"]])

        mixed_folder_and_sibling = tier.twins(["Briefs/guide.md", "Briefs/Guide.md", "briefs/guide.md"])
        self.assertEqual(mixed_folder_and_sibling, [["Briefs", "briefs"], ["Briefs/Guide.md", "Briefs/guide.md"]])

        mixed_folder_and_decoy = tier.twins(["Briefs/guide.md", "briefs/guide.md", "briefs\uff0fguide.md"])
        self.assertEqual(
            mixed_folder_and_decoy,
            [["Briefs", "briefs"], ["Briefs/guide.md", "briefs/guide.md", "briefs\uff0fguide.md"]],
        )

        # Negative controls: first-meeting folder twins do not duplicate child matches; clean trees return [].
        self.assertEqual(tier.twins(["Briefs/a.md", "briefs/a.md"]), [["Briefs", "briefs"]])
        self.assertEqual(tier.twins(["briefs/guide.md", "briefs/notes.md", "road/tier.py"]), [])

    def test_codeowners_unseen_and_check_fast_needs_road_tests_cover_folded_wall_paths(self):
        hostile = [
            ".\u200b/REVIEW.md",
            ".\u200b/APPROVAL.md",
            "\u200b/APPROVAL.md",
            "docs/.\u200b./APPROVAL.md",
            ".\uff0fAPPROVAL.md",
            ".\u200b/PRODUCT_RULINGS.md",
            "packages/spine/.\u200b./.\u200b./road/tier.py",
            "road\uff0ftier.py",
        ]
        for path in hostile:
            with self.subTest(path=ascii(path)):
                self.assertTrue(fast.needs_road_tests([("A", path)], event_name="pull_request"))
                with self.assertRaises(tier.UnwritablePathError):
                    codeowners.unseen([path], MAP)

        # Defense-in-depth on codeowners.unseen even if require_writable were bypassed.
        founder_hostile = [
            ".\u200b/APPROVAL.md",
            ".\uff0fAPPROVAL.md",
            ".\u200b/REVIEW.md",
            "packages/spine/.\u200b./.\u200b./road/tier.py",
            "road\uff0ftier.py",
        ]
        with patch.object(tier, "require_writable", return_value=None):
            self.assertEqual(codeowners.unseen(founder_hostile, MAP), founder_hostile)
        self.assertFalse(fast.needs_road_tests([("M", "docs/plain_note.md")], event_name="pull_request"))


class Item2DockerfileDependencyHardeningTests(unittest.TestCase):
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

        # Negative control: `# syntax=` after a blank line is an ordinary comment, not a parser directive.
        comment_only = f"\n# syntax=docker/dockerfile:1\nFROM {PYTHON_PINNED}\n"
        self.assertEqual(dependencies.check_locks(self._write_lock_tree(comment_only))[0], "ok")

    def test_copy_from_enforces_digests_and_respects_defined_stages(self):
        base = f"FROM {NODE_PINNED} AS Console\nFROM {PYTHON_PINNED}\n"
        for bad_copy in (
            "COPY --from=alpine:3.20 /bin/sh /tmp/sh\n",
            'COPY --from="alpine:3.20" /bin/sh /tmp/sh\n',
            'COPY --chown="1000 1000" --from=alpine:3.20 /bin/sh /tmp/sh\n',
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
            "COPY --from=1 /app ./app\n",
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
            "RUN --mount=type=bind,from=alpine:3.20,target=/mnt [\"sh\", \"-c\", \"ls\"]\n",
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

    def test_round2_flag_quoting_whitespace_directives_and_onbuild_cures(self):
        base = f"FROM {NODE_PINNED} AS console\nFROM {PYTHON_PINNED}\n"

        # [P1-1] Single-quote and ambiguous double-quote flag swallowing must fail closed.
        for bad_line in (
            "RUN --mount=type=cache,target=/tmp/a'b --mount=from=alpine:3.20,target=/mnt/c'd ls\n",
            "RUN --mount=type=cache,target=/tmp/a'b --mount=from=alpine:3.20,target=/mnt echo \\'\n",
            "COPY --exclude=a'b --from=alpine:3.20 /etc/os-release /tmp/a'b\n",
            'COPY --exclude=a"b --from=alpine:3.20 /etc/os-release /tmp/a"b\n',
            'RUN --mount=type=cache,target=/tmp/a"b --mount=from=alpine:3.20,target=/mnt/c"d ls\n',
            'RUN --mount="" ls\n',
        ):
            with self.subTest(p1_1=bad_line):
                tree = self._write_lock_tree(base + bad_line)
                self.assertEqual(dependencies.check_locks(tree)[0], "FAIL")

        # [P1-2] BuildKit horizontal whitespace (\x0b, \x0c) in FROM, COPY, RUN, and continuations.
        for bad_line in (
            "COPY \x0c--from=alpine:3.20 /bin/sh /tmp/sh\n",
            "RUN \x0b--mount=type=bind,from=alpine:3.20,target=/mnt ls\n",
            "FROM\x0calpine:3.20\n",
            "COPY --link\x0c--from=alpine:3.20 /bin/sh /tmp/sh\n",
            "COPY \\\x0c\n--from=alpine:3.20 /bin/sh /tmp/sh\n",
        ):
            with self.subTest(p1_2=ascii(bad_line)):
                tree = self._write_lock_tree(base + bad_line)
                self.assertEqual(dependencies.check_locks(tree)[0], "FAIL")

        # [P1-2] False-positive control: literal \x0b inside a RUN shell argument is not a line split.
        fp_control = base + "RUN printf 'fictional\x0bCOPY --from=alpine:3.20 /a /b'\n"
        self.assertEqual(dependencies.check_locks(self._write_lock_tree(fp_control))[0], "ok")

        # [P1-3] Duplicate parser directives and invalid # escape= values must fail closed.
        for bad_dockerfile in (
            "# escape=\\\n# escape=`\n" + base + "COPY \\\n  --from=alpine:3.20 /bin/sh /tmp/sh\n",
            "# escape=\\\n# escape=`\n" + base + "RUN \\\n  --mount=type=bind,from=alpine:3.20,target=/mnt ls\n",
            "# escape=`\n# escape=\\\n" + base + "COPY `\n  --from=alpine:3.20 /bin/sh /tmp/sh\n",
            "# escape=x\n" + base,
            "# escape=\n" + base,
            f"# syntax=docker/dockerfile:1@sha256:{DIGEST_C}\n# syntax=docker/dockerfile:1@sha256:{DIGEST_C}\n" + base,
            "# check=error=true\n# check=error=false\n" + base,
        ):
            with self.subTest(p1_3=ascii(bad_dockerfile[:40])):
                tree = self._write_lock_tree(bad_dockerfile)
                self.assertEqual(dependencies.check_locks(tree)[0], "FAIL")

        # [P1-3] Negative control: distinct directives (one of each) with valid values pass cleanly.
        distinct_directives = (
            f"# syntax=docker/dockerfile:1@sha256:{DIGEST_C}\n"
            "# escape=`\n"
            "# check=error=true\n"
            + base
            + "COPY `\n  --from=console /web/dist ./web/dist\n"
        )
        self.assertEqual(dependencies.check_locks(self._write_lock_tree(distinct_directives))[0], "ok")

        # [P2-1] ONBUILD COPY/RUN enforcement + multi-quoted mount spec preservation.
        for bad_onbuild in (
            "ONBUILD COPY --from=alpine:3.20 /bin/sh /tmp/sh\n",
            "ONBUILD RUN --mount=type=bind,from=alpine:3.20,target=/mnt ls\n",
            "ONBUILD COPY --from=console /web/dist ./web/dist\n",
            "ONBUILD RUN --mount=type=bind,from=console,target=/mnt ls\n",
            'RUN --mount="type=bind",from="alpine:3.20" ls\n',
            'RUN --mount=type=bind,"from"=alpine:3.20,target=/mnt ls\n',
        ):
            with self.subTest(p2_1_bad=bad_onbuild):
                tree = self._write_lock_tree(base + bad_onbuild)
                self.assertEqual(dependencies.check_locks(tree)[0], "FAIL")

        for good_p2_1 in (
            'RUN --mount="type=bind",from="console" ls\n',
            f"ONBUILD COPY --from={ALPINE_PINNED} /web/dist ./web/dist\n",
            f"ONBUILD RUN --mount=type=bind,from={ALPINE_PINNED},target=/mnt ls\n",
            'RUN --mount=type=cache,target="/tmp/a b" --mount=type=bind,from=console,target=/mnt ls\n',
        ):
            with self.subTest(p2_1_good=good_p2_1):
                tree = self._write_lock_tree(base + good_p2_1)
                self.assertEqual(dependencies.check_locks(tree)[0], "ok")

    def test_round3_directives_unicode_onbuild_and_linear_options(self):
        base = f"FROM {NODE_PINNED} AS console\nFROM {PYTHON_PINNED}\n"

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
                bad_syntax = prefix + "# syntax=alpine:3.20\n" + base
                self.assertEqual(dependencies.check_locks(self._write_lock_tree(bad_syntax))[0], "FAIL")
                bad_escape_copy = (
                    prefix
                    + "# escape=`\n"
                    + base
                    + "COPY \\\n  --from=alpine:3.20 /bin/sh /tmp/sh\n"
                )
                self.assertEqual(dependencies.check_locks(self._write_lock_tree(bad_escape_copy))[0], "FAIL")
                ambiguous_escape = (
                    prefix
                    + "# escape=`\n"
                    + base
                    + "COPY `\n  --from=console /web/dist ./web/dist\n"
                )
                self.assertEqual(dependencies.check_locks(self._write_lock_tree(ambiguous_escape))[0], "FAIL")

        # Negative control: benign `# owner=team` comment at top with no known directive after it stays ok.
        benign_header = "# owner=team\n" + base
        self.assertEqual(dependencies.check_locks(self._write_lock_tree(benign_header))[0], "ok")

        # Indented parser directives, non-[ \t\f] directive whitespace, and trailing vertical whitespace after escape.
        for bad_directive_df in (
            " # escape=`\n" + base + "COPY \\\n  --from=alpine:3.20 /bin/sh /tmp/sh\n",
            "\t# escape=`\n" + base + "RUN \\\n  --mount=type=bind,from=alpine:3.20,target=/mnt ls\n",
            "\x0c# escape=`\n" + base + "COPY \\\n  --from=alpine:3.20 /bin/sh /tmp/sh\n",
            "\u00a0# syntax=alpine:3.20\n" + base,
            "\u3000# syntax=alpine:3.20\n" + base,
            "#\u00a0syntax=alpine:3.20\n" + base,
            f"#\u00a0syntax=docker/dockerfile:1@sha256:{DIGEST_C}\n# escape=`\n" + base,
            "# syntax\u00a0=alpine:3.20\n" + base,
            "#\u00a0escape=`\n" + f"FR\\\nOM {PYTHON_PINNED}\n",
            "# escape\u3000=`\n" + base,
            "#\x0bescape=`\n" + base,
            "#\x1cescape=`\n" + base,
            "#\x0bfoo=bar\n# escape=`\n" + base,
            "#\u00a0foo=bar\n# escape=`\n" + base + "COPY \\\n  --from=alpine:3.20 /bin/sh /tmp/sh\n",
            base + "RUN echo hi \\\x0c\nFROM alpine:3.20\n",
            base + "RUN echo hi \\\x0b\nCOPY --from=alpine:3.20 /bin/sh /tmp/sh\n",
        ):
            with self.subTest(bad_directive=ascii(bad_directive_df[:36])):
                self.assertEqual(dependencies.check_locks(self._write_lock_tree(bad_directive_df))[0], "FAIL")

        # Unicode re.I lookalikes (U+017F long s, U+212A Kelvin K) are NOT parser directives or instructions.
        for lookalike_directive in (
            "# e\u017fcape=`\n" + base + "COPY \\\n  --from=alpine:3.20 /bin/sh /tmp/sh\n",
            "# e\u017fcape=`\n" + base + "RUN \\\n  --mount=type=bind,from=alpine:3.20,target=/mnt ls\n",
        ):
            with self.subTest(lookalike_escape=ascii(lookalike_directive[:36])):
                # Escape stays '\', so '\'-continued unpinned COPY/RUN is still caught!
                self.assertEqual(dependencies.check_locks(self._write_lock_tree(lookalike_directive))[0], "FAIL")

        # Ordinary comment with U+017F / U+212A does not match syntax/check and breaks directive loop cleanly.
        for benign_lookalike in (
            "# \u017fyntax=not-a-directive\n" + base,
            "# chec\u212a=not-a-directive\n" + base,
        ):
            with self.subTest(benign_lookalike=ascii(benign_lookalike[:36])):
                self.assertEqual(dependencies.check_locks(self._write_lock_tree(benign_lookalike))[0], "ok")

        # Non-ASCII Kelvin/long-s lookalikes on FROM/COPY/RUN cannot match ASCII instructions.
        self.assertEqual(
            dependencies.external_images(base + "f\u017fom alpine:3.20\ncopy\u017f --from=alpine:3.20 /a /b\n"),
            [NODE_PINNED, PYTHON_PINNED],
        )

        # ONBUILD COPY/RUN must NOT exempt local stage names (even `FROM scratch AS alpine`).
        onbuild_stage_base = f"FROM scratch AS alpine\nFROM {PYTHON_PINNED}\n"
        for bad_onbuild_stage in (
            "ONBUILD COPY --from=alpine /bin/sh /tmp/sh\n",
            "ONBUILD RUN --mount=type=bind,from=alpine,target=/mnt ls\n",
            "ONBUILD ONBUILD COPY --from=alpine /bin/sh /tmp/sh\n",
        ):
            with self.subTest(onbuild_stage=bad_onbuild_stage):
                self.assertEqual(
                    dependencies.check_locks(self._write_lock_tree(onbuild_stage_base + bad_onbuild_stage))[0],
                    "FAIL",
                )

        # Deterministic O(N) scaling in _leading_options() on long quoted horizontal-whitespace runs.
        long_opt = '--flag="' + (" " * 8000) + 'x" arg'
        started = time.monotonic()
        parsed = dependencies._leading_options(long_opt)
        elapsed = time.monotonic() - started
        self.assertEqual(parsed, ['--flag="' + (" " * 8000) + 'x"'])
        self.assertLess(elapsed, 0.5)


class Item3CheckFastTriggerAndDiscoveryTests(unittest.TestCase):
    def test_floor_test_and_extra_files_trigger_road_tests(self):
        for path in (
            "README.md",
            "readme.md",
            "packages/spine/tests/test_policy_floors.py",
            "web/src/review_response_words.json",
            "exchange/DERIVED-FLOORS-PACKET-r2.md",
            "db/bootstrap.py",
            "DB/Bootstrap.py",
            "db/__init__.py",
            "Dockerfile",
            "dockerfile",
            "ROUTINE_OPERATIONS.md",
            "routine_operations.md",
        ):
            with self.subTest(path=path):
                self.assertTrue(fast.needs_road_tests([("M", path)], event_name="pull_request"))

        # Negative controls: ordinary non-walled product/test/prose changes remain fast on pull_request.
        for skipped in (
            "packages/spine/walk.py",
            "packages/spine/tests/test_plain.py",
            "docs/plain_note.md",
            "web/src/App.tsx",
        ):
            with self.subTest(skipped=skipped):
                self.assertFalse(fast.needs_road_tests([("M", skipped)], event_name="pull_request"))

    def test_road_tests_ignores_directories_matching_test_glob(self):
        with tempfile.TemporaryDirectory() as tmp:
            road_dir = os.path.join(tmp, "road")
            os.makedirs(os.path.join(road_dir, "test_fake.py"))
            with open(os.path.join(road_dir, "test_real.py"), "w", encoding="utf-8") as fh:
                fh.write("import unittest\n")
            self.assertEqual(fast.road_tests(tmp), ["road/test_real.py"])


class Item4HarnessGlobsAndStatusHardeningTests(unittest.TestCase):
    def test_nested_cursor_devin_windsurf_are_wall_rule_and_codeowned(self):
        for path in (
            ".cursor/rules.md",
            "packages/spine/.cursor/rules.md",
            ".devin/config.json",
            "web/.devin/config.json",
            ".windsurf/rules.md",
            "a/b/.windsurf/rules.md",
            "web/.CURSOR/rules.md",
            "web/.Devin/config.json",
            "web/.WindSurf/rules.md",
        ):
            with self.subTest(path=path):
                klass, _rule, needs = tier.measure(path, MAP)
                self.assertEqual(klass, "WALL-RULE")
                self.assertEqual(needs, ("suite", "attack", "founder"))

        rendered = codeowners.render(MAP)
        with open(os.path.join(ROOT, ".github", "CODEOWNERS"), encoding="utf-8") as fh:
            actual = fh.read()
        self.assertEqual(actual, rendered)
        for pattern in ("**/.cursor/", "**/.devin/", "**/.windsurf/"):
            self.assertIn(pattern, rendered)
        self.assertEqual(
            codeowners.unseen(["packages/spine/.cursor/x", "web/.devin/x", "a/b/.windsurf/x"], MAP),
            [],
        )
        self.assertEqual(codeowners.unseen(["web/.Cursor/x"], MAP), ["web/.Cursor/x"])

    def test_attack_status_counting_rejects_missing_empty_or_invalid_creator_even_when_unbound(self):
        url = f"https://api.github.com/repos/o/r/statuses/{SHA}"
        base = {"context": "attack", "state": "success", "url": url}
        bad_statuses = [
            dict(base),
            {**base, "creator": None},
            {**base, "creator": {}},
            {**base, "creator": {"login": None}},
            {**base, "creator": {"login": ""}},
            {**base, "creator": {"login": "   "}},
            {**base, "creator": "not-a-dict"},
            {**base, "creator": {"login": 42}},
            {**base, "creator": {"login": "github-actions[bot]"}},
            {**base, "creator": {"login": " github-actions[bot] "}},
        ]
        for ctx in ("attack", "approval"):
            with self.subTest(context=ctx):
                items = [{**s, "context": ctx} for s in bad_statuses]
                self.assertEqual(attack_status.counting(items, ("", True), SHA, context=ctx), [])
                good = {**base, "context": ctx, "creator": {"login": "fictional-reviewer"}}
                self.assertEqual(attack_status.counting([*items, good], ("", True), SHA, context=ctx), [good])
                self.assertEqual(
                    attack_status.counting([good], ("fictional-reviewer", False), SHA, context=ctx),
                    [good],
                )
                self.assertEqual(
                    attack_status.counting([good], ("other-reviewer", False), SHA, context=ctx),
                    [],
                )

    def test_approval_name_of_and_read_record_block_fullwidth_parens_and_empty_integration(self):
        self.assertEqual(approval_status.name_of("Orchestrator Session \uff08Model A\uff09"), "orchestrator session")
        self.assertEqual(approval_status.name_of("\uff08only a parenthesis\uff09"), "")
        self.assertEqual(approval_status.name_of("\u200b\u034f\uff08only a parenthesis\uff09"), "")
        self.assertEqual(
            approval_status.name_of("Orchestrator\u200b Session \uff08Model A\uff09"),
            "orchestrator session",
        )

        # Fullwidth parenthesis self-approval and parenthetical-only approver must fail closed.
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

        # Invisible / whitespace / punctuation-only Integration lines must fail closed.
        for bad_integration in ("\u200b", "   ", ".", "---", "\ufeff\u200b...", "\u3164"):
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

    def test_round2_approval_blocks_cc_controls_braille_blank_and_non_alnum_roles(self):
        # [P2-2] Cc controls and U+2800 cannot bypass role separation, duplicate APPROVAL:, or empty-role checks.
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
            "braille blank integration": _sample_approval_record(integration="\u2800"),
            "nul integration": _sample_approval_record(integration="\x00"),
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

    def test_round3_approval_whitespace_controls_nonchars_and_header_injection(self):
        # All 8 Cc whitespace controls + blank fillers fold to single space in name_of() and trigger self-approval refusal.
        ws_controls = ("\x0b", "\x0c", "\r", "\x1c", "\x1d", "\x1e", "\x1f", "\x85", "\u2800", "\u3164")
        for ch in ws_controls:
            with self.subTest(ws_control=ascii(ch)):
                self.assertEqual(approval_status.name_of(f"Maker{ch}Session"), "maker session")
                with self.assertRaisesRegex(ValueError, "made the change"):
                    approval_status.read_record(_sample_approval_record(approved_by=f"Maker{ch}Session"), SHA)

        # CLI approval_status.main() rejects whitespace-control self-approval (including bare \r) with exit 2.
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

        # Noncharacter U+FDD0 stripped from name_of(), read_record(), and APPROVAL: guard.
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


if __name__ == "__main__":
    unittest.main()
