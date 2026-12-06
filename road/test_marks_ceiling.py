#!/usr/bin/env python3
"""Tests for the non-increasing expected-failure mark ceiling (Python + Web)
and fail-closed CLI entrypoints on road/scan.py and road/expected_failures.py.

Drives road/check-fast, road/expected_failures.py, and road/scan.py through
their public entrypoints on small git repositories in temporary directories
and (read-only) on the real tree. Fictional data only (example.edu); no
network, no database, no wall clock.
    python3 road/test_marks_ceiling.py
"""
import contextlib
import importlib.util
import io
import os
import re
import subprocess
import sys
import tempfile
import textwrap
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import codeowners  # noqa: E402
import expected_failures  # noqa: E402
import scan  # noqa: E402
import suite  # noqa: E402
import tier  # noqa: E402

_fast_spec = importlib.util.spec_from_loader(
    "check_fast",
    importlib.machinery.SourceFileLoader("check_fast", os.path.join(HERE, "check-fast")),
)
fast = importlib.util.module_from_spec(_fast_spec)
_fast_spec.loader.exec_module(fast)

KEY = "AKIA" + "0" * 16  # fictional AWS-shaped key for scan tests
WAIVER_FILE = "road/expected_failure_waivers.toml"

PY_PASSING = "import unittest\nclass T(unittest.TestCase):\n    def test_ok(self): pass\n"
WEB_PASSING = "it('plain web test', () => {})\n"


def _own_env():
    return {
        k: v for k, v in os.environ.items()
        if not k.startswith("GIT_") and not k.startswith("PYTHON")
    }


def _git(repo, *args):
    return subprocess.run(
        [
            "git", "-C", repo,
            "-c", "user.name=fictional-tester",
            "-c", "user.email=tester@example.edu",
            "-c", "core.hooksPath=/dev/null",
            "-c", "commit.gpgsign=false",
            *args,
        ],
        capture_output=True, text=True, check=True, env=_own_env(),
    ).stdout.strip()


def _put(root, rel, text=""):
    full = os.path.join(root, rel)
    os.makedirs(os.path.dirname(full), exist_ok=True)
    with open(full, "w", encoding="utf-8") as fh:
        fh.write(text)
    return full


def _commit(repo, msg, **files):
    for rel, text in files.items():
        if text is None:
            full = os.path.join(repo, rel)
            if os.path.exists(full) or os.path.islink(full):
                os.remove(full)
        else:
            _put(repo, rel, text)
    _git(repo, "add", "-A")
    _git(repo, "commit", "-qm", msg)
    return _git(repo, "rev-parse", "HEAD")


def _py_mark_src(cls_name, method_name, target_path, condition="fictional receipt pending"):
    return textwrap.dedent(f"""\
        import unittest

        class {cls_name}(unittest.TestCase):
            @unittest.expectedFailure
            def {method_name}(self):
                \"\"\"EXPECTED_FAILURE: {condition}
                EXPECTED_FAILURE_PATH: {target_path}
                \"\"\"
                self.fail('fictional pending failure')
    """)


def _web_mark_src(title, target_path, condition="fictional web receipt pending", fn="it.fails"):
    return (
        f"// EXPECTED_FAILURE: {condition}\n"
        f"// EXPECTED_FAILURE_PATH: {target_path}\n"
        f"{fn}('{title}', () => {{ throw new Error('fictional failure') }})\n"
    )


class CeilingRepoMixin:
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory(prefix="marks-ceiling-")
        self.addCleanup(self._tmp.cleanup)
        self.dir = os.path.realpath(self._tmp.name)

    def make_repo(self, *, with_web=True, py_files=None, web_files=None, extra_files=None, subdir="tree"):
        tree = os.path.join(self.dir, subdir)
        _put(tree, "evals/run_evals.py", textwrap.dedent("""\
            GATES = [("canon-pins", "python3 -c pass"), ("spine-statespec", "false"), ("db-apply", "false")]
            GATE_CHECKS = [("pii-lint", "python3 -m unittest packages.spine.tests.test_register")]
            GATE_CHECK_WAIVERS = {}
            def run_card_guard(): return True
        """))
        _put(tree, f"{suite.TESTS}/test_register.py", PY_PASSING)
        _put(tree, f"{suite.TESTS}/test_plain.py", PY_PASSING)
        for rel, body in (py_files or {}).items():
            _put(tree, rel, body)
        if with_web:
            _put(tree, "web/src/plain.test.tsx", WEB_PASSING)
            _put(tree, "web/src/session.ts", "export const ok = true\n")
            for rel, body in (web_files or {}).items():
                _put(tree, rel, body)
        _put(tree, "packages/spine/writer.py", "def write(): return True\n")
        _put(tree, "road/test_road.py", "pass\n")
        _put(tree, "road/test_checks.py", "pass\n")
        with open(os.path.join(HERE, "path_map.toml"), encoding="utf-8") as fh:
            _put(tree, "road/path_map.toml", fh.read())
        _put(tree, ".github/CODEOWNERS", codeowners.render(tier.load_map()))
        _put(tree, "road/requirements.txt", "--require-hashes\n--only-binary=:all:\nexample==1.0 --hash=sha256:" + "0" * 64 + "\n")
        _put(tree, f"{suite.TESTS}/db_util.py", 'IMAGE = "pgvector/pgvector:pg18@sha256:' + "a" * 64 + '"\n')
        _put(tree, "Dockerfile", "FROM node:26-slim@sha256:" + "c" * 64 + "\nFROM python:3.14-slim@sha256:" + "b" * 64 + "\n")
        _put(tree, "AGENTS.md", "x\n")
        _put(tree, "CLAUDE.md", "x\n")
        _put(tree, WAIVER_FILE, "waivers = []\n")
        for rel, body in (extra_files or {}).items():
            _put(tree, rel, body)
        _git(tree, "init", "-q", "-b", "main")
        _git(tree, "add", "-A")
        _git(tree, "commit", "-qm", "base")
        _git(tree, "update-ref", "refs/remotes/origin/main", "HEAD")
        return tree

    def run_fast(self, tree, *extra_args):
        with contextlib.redirect_stdout(io.StringIO()) as out:
            code = fast.main(["--tree", tree, *extra_args])
        output = out.getvalue()
        lines = output.splitlines()
        checks = {
            m.group(2): m.group(1)
            for line in lines
            if (m := re.match(r"(ok|note|FAIL) +[0-9.]+s  ([^:]+):", line))
        }
        return code, checks, output


class ExpectedFailureCeilingTests(CeilingRepoMixin, unittest.TestCase):
    def test_net_new_python_mark_fails_closed(self):
        tree = self.make_repo(with_web=False)
        _put(tree, f"{suite.TESTS}/test_plain.py", _py_mark_src("Sample", "test_new_fail", "packages/spine/writer.py"))
        code, checks, output = self.run_fast(tree)
        self.assertEqual(code, 1, output)
        self.assertEqual(checks["expected failures"], "FAIL", output)
        self.assertIn("packages.spine.tests.test_plain.Sample.test_new_fail", output)

    def test_net_new_web_mark_fails_closed(self):
        tree = self.make_repo(with_web=True)
        _put(
            tree,
            "web/src/session.test.tsx",
            _web_mark_src("adds a new web xfail", "web/src/session.ts"),
        )
        code, checks, output = self.run_fast(tree)
        self.assertEqual(code, 1, output)
        self.assertEqual(checks["expected failures"], "FAIL", output)
        self.assertIn(r"web/src/session.test.tsx \x3e adds a new web xfail", output)

    def test_cross_suite_swap_cannot_offset_web_increase_with_python_cure(self):
        tree = self.make_repo(
            with_web=True,
            py_files={
                f"{suite.TESTS}/test_marked.py": _py_mark_src("PySample", "test_old", "packages/spine/writer.py"),
            },
        )
        _put(tree, f"{suite.TESTS}/test_marked.py", PY_PASSING)
        _put(tree, "web/src/session.test.tsx", _web_mark_src("sneaks web mark", "web/src/session.ts"))
        code, checks, output = self.run_fast(tree)
        self.assertEqual(code, 1, output)
        self.assertEqual(checks["expected failures"], "FAIL", output)
        self.assertIn(r"web/src/session.test.tsx \x3e sneaks web mark", output)

    def test_cross_suite_swap_cannot_offset_python_increase_with_web_cure(self):
        tree = self.make_repo(
            with_web=True,
            web_files={
                "web/src/session.test.tsx": _web_mark_src("existing web mark", "web/src/session.ts"),
            },
        )
        _put(tree, "web/src/session.test.tsx", WEB_PASSING)
        _put(tree, f"{suite.TESTS}/test_plain.py", _py_mark_src("PySample", "test_sneak", "packages/spine/writer.py"))
        code, checks, output = self.run_fast(tree)
        self.assertEqual(code, 1, output)
        self.assertEqual(checks["expected failures"], "FAIL", output)
        self.assertIn("packages.spine.tests.test_plain.PySample.test_sneak", output)

    def test_net_reduced_and_one_for_one_swapped_marks_pass(self):
        tree = self.make_repo(
            with_web=True,
            py_files={
                f"{suite.TESTS}/test_py1.py": _py_mark_src("Py1", "test_a", "packages/spine/writer.py", "py cond a"),
                f"{suite.TESTS}/test_py2.py": _py_mark_src("Py2", "test_b", "packages/spine/writer.py", "py cond b"),
            },
            web_files={
                "web/src/w1.test.tsx": _web_mark_src("web a", "web/src/session.ts", "web cond a"),
                "web/src/w2.test.tsx": _web_mark_src("web b", "web/src/session.ts", "web cond b"),
            },
        )
        _put(tree, f"{suite.TESTS}/test_py2.py", PY_PASSING)
        _put(tree, f"{suite.TESTS}/test_py3.py", _py_mark_src("Py3", "test_c", "packages/spine/writer.py", "py cond c"))
        _put(tree, "web/src/w2.test.tsx", WEB_PASSING)
        code, checks, output = self.run_fast(tree)
        self.assertEqual(code, 0, output)
        self.assertIn("expected failures", checks)
        self.assertNotEqual(checks["expected failures"], "FAIL")

    def test_ratchet_tightens_on_new_base_after_cure(self):
        tree = self.make_repo(
            with_web=True,
            web_files={
                "web/src/w1.test.tsx": _web_mark_src("web a", "web/src/session.ts"),
            },
        )
        cured = _commit(tree, "cure web mark", **{"web/src/w1.test.tsx": WEB_PASSING})
        _git(tree, "update-ref", "refs/remotes/origin/main", cured)
        _put(tree, "web/src/w1.test.tsx", _web_mark_src("reintroduced mark", "web/src/session.ts"))
        code, checks, output = self.run_fast(tree)
        self.assertEqual(code, 1, output)
        self.assertEqual(checks["expected failures"], "FAIL", output)
        self.assertIn(r"web/src/w1.test.tsx \x3e reintroduced mark", output)

    def test_touching_web_marked_path_reports_the_web_mark(self):
        tree = self.make_repo(
            with_web=True,
            web_files={
                "web/src/w1.test.tsx": _web_mark_src(
                    "pending session defect",
                    "web/src/session.ts",
                    condition="issue 941, session survives shell remount",
                ),
                "web/src/w_other.test.tsx": _web_mark_src(
                    "unrelated defect",
                    "packages/spine/writer.py",
                    condition="unrelated condition",
                ),
            },
        )
        _put(tree, "web/src/session.ts", "export const ok = false\n")
        code, checks, output = self.run_fast(tree)
        self.assertEqual(code, 0, output)
        self.assertIn(r"web/src/w1.test.tsx \x3e pending session defect: issue 941, session survives shell remount", output)
        self.assertNotIn("unrelated defect", output)

    def test_malformed_or_unparseable_base_fails_closed(self):
        tree = self.make_repo(
            with_web=False,
            py_files={
                f"{suite.TESTS}/test_bad.py": textwrap.dedent("""\
                    import unittest
                    class Bad(unittest.TestCase):
                        @unittest.expectedFailure
                        def test_bad(self):
                            \"\"\"EXPECTED_FAILURE: missing path\"\"\"
                            pass
                """),
            },
        )
        _put(tree, f"{suite.TESTS}/test_bad.py", PY_PASSING)
        code, checks, output = self.run_fast(tree)
        self.assertEqual(code, 1, output)
        self.assertEqual(checks["expected failures"], "FAIL", output)

    def test_malformed_web_mark_or_disallowed_file_fails_closed(self):
        tree = self.make_repo(with_web=True)
        _put(tree, "web/src/bad.test.ts", _web_mark_src("wrong suffix", "web/src/session.ts"))
        code, checks, output = self.run_fast(tree)
        self.assertEqual(code, 1, output)
        self.assertEqual(checks["expected failures"], "FAIL", output)

    def test_waiver_file_is_wall_rule(self):
        m = tier.load_map()
        klass, _rule = tier.classify(WAIVER_FILE, m)
        self.assertEqual(klass, "WALL-RULE")
        self.assertIn("founder", tier.NEEDS[klass])

    def test_waiver_tamper_resistance(self):
        tree = self.make_repo(with_web=True)
        _put(
            tree,
            f"{suite.TESTS}/test_plain.py",
            "# WAIVER: approved\n" + _py_mark_src("Sample", "test_bypass", "packages/spine/writer.py"),
        )
        code, checks, output = self.run_fast(tree)
        self.assertEqual(code, 1, output)
        self.assertEqual(checks["expected failures"], "FAIL", output)

        _put(
            tree,
            WAIVER_FILE,
            '[[waivers]]\nid = "packages.spine.tests.test_plain.Sample.test_bypass"\n'
            'kind = "python"\nreason = "founder waived for test"\n',
        )
        code, checks, output = self.run_fast(tree)
        self.assertEqual(code, 0, output)

        _put(
            tree,
            f"{suite.TESTS}/test_second.py",
            _py_mark_src("Second", "test_unwaived", "packages/spine/writer.py"),
        )
        code, checks, output = self.run_fast(tree)
        self.assertEqual(code, 1, output)
        self.assertEqual(checks["expected failures"], "FAIL", output)
        self.assertIn("test_unwaived", output)

        os.remove(os.path.join(tree, f"{suite.TESTS}/test_second.py"))
        _commit(tree, "land waived mark")
        cured = _commit(tree, "cure waived mark", **{f"{suite.TESTS}/test_plain.py": PY_PASSING})
        _git(tree, "update-ref", "refs/remotes/origin/main", cured)
        _put(tree, f"{suite.TESTS}/test_plain.py", _py_mark_src("Sample", "test_bypass", "packages/spine/writer.py"))
        code, checks, output = self.run_fast(tree)
        self.assertEqual(code, 1, output)
        self.assertEqual(checks["expected failures"], "FAIL", output)


    def test_malformed_web_base_and_hiding_forms_fail_closed(self):
        # Malformed web mark in base snapshot fails closed when file is changed
        tree = self.make_repo(
            with_web=True,
            web_files={
                "web/src/bad_base.test.tsx": "// EXPECTED_FAILURE: missing path\nit.fails('x', () => {})\n",
            },
        )
        _put(tree, "web/src/bad_base.test.tsx", WEB_PASSING)
        code, checks, output = self.run_fast(tree)
        self.assertEqual(code, 1, output)
        self.assertEqual(checks["expected failures"], "FAIL", output)

        # Hiding an expected failure behind it.skip or { fails: true } fails closed
        for hidden_src in (
            "it.skip('hidden', () => {})\n",
            "it('hidden option', { fails: true }, () => {})\n",
        ):
            with self.subTest(hidden_src=hidden_src):
                t2 = self.make_repo(with_web=True)
                _put(t2, "web/src/hide.test.tsx", hidden_src)
                c2, ch2, out2 = self.run_fast(t2)
                self.assertEqual(c2, 1, out2)
                self.assertEqual(ch2["expected failures"], "FAIL", out2)

    def test_python_symlink_and_history_without_base_tests_fail_closed(self):
        tree = self.make_repo(with_web=False)
        target = _put(tree, "packages/spine/helper_target.py", _py_mark_src("Sym", "test_sym", "packages/spine/writer.py"))
        os.symlink(target, os.path.join(tree, f"{suite.TESTS}/test_sym.py"))
        code, checks, output = self.run_fast(tree)
        self.assertEqual(code, 1, output)
        self.assertEqual(checks["expected failures"], "FAIL", output)

    def test_history_with_base_tests_verifies_web_and_python_swap(self):
        tree = self.make_repo(
            with_web=True,
            py_files={f"{suite.TESTS}/test_old.py": _py_mark_src("Old", "test_old", "packages/spine/writer.py")},
            web_files={"web/src/old.test.tsx": _web_mark_src("old web", "web/src/session.ts")},
        )
        base = _git(tree, "rev-parse", "HEAD")
        candidate = _commit(
            tree,
            "swap python and web marks",
            **{
                f"{suite.TESTS}/test_old.py": PY_PASSING,
                f"{suite.TESTS}/test_new.py": _py_mark_src("New", "test_new", "packages/spine/writer.py"),
                "web/src/old.test.tsx": WEB_PASSING,
                "web/src/new.test.tsx": _web_mark_src("new web", "web/src/session.ts"),
            },
        )
        _git(tree, "config", "uploadpack.allowFilter", "true")
        history = os.path.join(self.dir, "history")
        _git(self.dir, "clone", "-q", "--no-checkout", "--filter=blob:none", "file://" + tree, history)
        _git(history, "remote", "set-url", "origin", "file://" + os.path.join(self.dir, "absent"))
        self.assertEqual(_git(history, "rev-parse", "HEAD"), candidate)

        # Without --base-tests, omitted base blobs fail closed
        c_no_base, ch_no_base, out_no_base = self.run_fast(tree, "--history", history, "--base", base)
        self.assertEqual(c_no_base, 1, out_no_base)
        self.assertEqual(ch_no_base["expected failures"], "FAIL", out_no_base)
        self.assertIn("base test source unavailable:", out_no_base)

        # Old checks.yml sparse-checkout with --filter=blob:none lacks web tests and fails closed
        old_base_tests = os.path.join(self.dir, "base-tests-old")
        _git(self.dir, "clone", "-q", "--no-checkout", "--filter=blob:none", "file://" + tree, old_base_tests)
        _git(old_base_tests, "sparse-checkout", "set", "--no-cone", f"/{suite.TESTS}/test*.py", f"!/{suite.TESTS}/test*.py/")
        _git(old_base_tests, "checkout", "-q", base)
        _git(old_base_tests, "remote", "set-url", "origin", "file://" + os.path.join(self.dir, "absent"))
        c_old, ch_old, out_old = self.run_fast(
            tree, "--history", history, "--base", base, "--base-tests", old_base_tests
        )
        self.assertEqual(c_old, 1, out_old)
        self.assertEqual(ch_old["expected failures"], "FAIL", out_old)
        self.assertIn("lacks the source", out_old)
        self.assertIn("web/src/old.test.tsx", out_old)

        updated_sparse = (
            f"/{suite.TESTS}/test*.py",
            f"!/{suite.TESTS}/test*.py/",
            "/web/src/**/*.test.tsx",
            "!/web/src/**/*.test.tsx/",
            f"/{WAIVER_FILE}",
            "!/sheets/",
            "!/exchange/founder-lane/",
            "!/exchange/sealed-lane/",
            "!*DOSSIER*",
            "!/crucible/ANSWERS*",
            "!.env*",
            "!*[Dd][Oo][Ss][Ss][Ii][Ee][Rr]*",
        )

        # Updated checks.yml sparse-checkout with --filter=blob:none brings Python tests, web tests, and waivers
        base_tests = os.path.join(self.dir, "base-tests")
        _git(self.dir, "clone", "-q", "--no-checkout", "--filter=blob:none", "file://" + tree, base_tests)
        _git(base_tests, "sparse-checkout", "set", "--no-cone", *updated_sparse)
        _git(base_tests, "checkout", "-q", base)
        _git(base_tests, "remote", "set-url", "origin", "file://" + os.path.join(self.dir, "absent"))
        c_with_base, ch_with_base, out_with_base = self.run_fast(
            tree, "--history", history, "--base", base, "--base-tests", base_tests
        )
        self.assertEqual(c_with_base, 0, out_with_base)
        self.assertEqual(ch_with_base["expected failures"], "ok", out_with_base)

        # Verify nested web test + waiver diff fails closed under old sparse-checkout and passes under updated checkout
        tree2 = self.make_repo(
            with_web=True,
            subdir="tree2",
            web_files={"web/src/console/nested.test.tsx": _web_mark_src("nested web", "web/src/session.ts")},
        )
        base2 = _git(tree2, "rev-parse", "HEAD")
        _commit(
            tree2,
            "waive nested web mark",
            **{
                "web/src/console/nested2.test.tsx": _web_mark_src("nested two", "web/src/session.ts"),
                WAIVER_FILE: '[[waivers]]\nid = "web/src/console/nested2.test.tsx > nested two"\nkind = "web"\nreason = "founder waived"\n',
            },
        )
        _git(tree2, "config", "uploadpack.allowFilter", "true")
        hist2 = os.path.join(self.dir, "hist2")
        _git(self.dir, "clone", "-q", "--no-checkout", "--filter=blob:none", "file://" + tree2, hist2)
        _git(hist2, "remote", "set-url", "origin", "file://" + os.path.join(self.dir, "absent"))

        old_bt2 = os.path.join(self.dir, "old-bt2")
        _git(self.dir, "clone", "-q", "--no-checkout", "--filter=blob:none", "file://" + tree2, old_bt2)
        _git(old_bt2, "sparse-checkout", "set", "--no-cone", f"/{suite.TESTS}/test*.py", f"!/{suite.TESTS}/test*.py/")
        _git(old_bt2, "checkout", "-q", base2)
        _git(old_bt2, "remote", "set-url", "origin", "file://" + os.path.join(self.dir, "absent"))
        c_old2, ch_old2, out_old2 = self.run_fast(tree2, "--history", hist2, "--base", base2, "--base-tests", old_bt2)
        self.assertEqual(c_old2, 1, out_old2)
        self.assertEqual(ch_old2["expected failures"], "FAIL", out_old2)
        self.assertIn(WAIVER_FILE, out_old2)

        bt2 = os.path.join(self.dir, "bt2")
        _git(self.dir, "clone", "-q", "--no-checkout", "--filter=blob:none", "file://" + tree2, bt2)
        _git(bt2, "sparse-checkout", "set", "--no-cone", *updated_sparse)
        _git(bt2, "checkout", "-q", base2)
        _git(bt2, "remote", "set-url", "origin", "file://" + os.path.join(self.dir, "absent"))
        c2, ch2, out2 = self.run_fast(tree2, "--history", hist2, "--base", base2, "--base-tests", bt2)
        self.assertEqual(c2, 0, out2)
        self.assertEqual(ch2["expected failures"], "ok", out2)

    def test_backward_compatible_read_marks(self):
        src = _py_mark_src("Compat", "test_compat", "packages/spine/writer.py", "compat condition")
        got = expected_failures.read_marks(src, "packages/spine/tests/test_compat.py")
        self.assertEqual(
            got,
            {
                "packages.spine.tests.test_compat.Compat.test_compat": expected_failures.Mark(
                    "compat condition", ("packages/spine/writer.py",)
                )
            },
        )
        self.assertTrue(expected_failures.is_test_source("packages/spine/tests/test_compat.py"))
        self.assertFalse(expected_failures.is_test_source("packages/spine/tests/helper.py"))


class FailClosedCLITests(CeilingRepoMixin, unittest.TestCase):
    def _run_cli(self, script, *args, cwd=None):
        return subprocess.run(
            [sys.executable, os.path.join(HERE, script), *args],
            cwd=cwd or self.dir,
            capture_output=True,
            text=True,
            env=_own_env(),
        )

    def test_scan_cli_fails_closed_on_missing_or_invalid_args(self):
        for args in ((), ("--bogus",), ("--tree", self.dir), ("--tree", os.path.join(self.dir, "missing"), "--base", "HEAD")):
            with self.subTest(args=args):
                res = self._run_cli("scan.py", *args)
                self.assertEqual(res.returncode, 2, (args, res.stdout, res.stderr))
                self.assertTrue(res.stderr.strip(), (args, res.stdout, res.stderr))

    def test_scan_cli_runs_real_scan_clean_and_violation(self):
        clean = _put(self.dir, "clean.py", "x = 1\n")
        dirty = _put(self.dir, "dirty.py", f"secret = '{KEY}'\n")
        res_clean = self._run_cli("scan.py", clean)
        self.assertEqual(res_clean.returncode, 0, res_clean.stdout + res_clean.stderr)
        res_dirty = self._run_cli("scan.py", dirty)
        self.assertNotEqual(res_dirty.returncode, 0)
        self.assertEqual(res_dirty.returncode, 1, res_dirty.stdout + res_dirty.stderr)
        self.assertIn("dirty.py:1", res_dirty.stdout + res_dirty.stderr)
        self.assertNotIn(KEY, res_dirty.stdout + res_dirty.stderr)

        tree = self.make_repo(with_web=False)
        self.assertEqual(self._run_cli("scan.py", "--tree", tree, "--base", "main").returncode, 0)
        _put(tree, "leaked.txt", f"token={KEY}\n")
        res_tree = self._run_cli("scan.py", "--tree", tree, "--base", "main")
        self.assertEqual(res_tree.returncode, 1, res_tree.stdout + res_tree.stderr)
        self.assertIn("leaked.txt:1", res_tree.stdout + res_tree.stderr)
        self.assertNotIn(KEY, res_tree.stdout + res_tree.stderr)
        res_bad_base = self._run_cli("scan.py", "--tree", tree, "--base", "0" * 40)
        self.assertEqual(res_bad_base.returncode, 2, res_bad_base.stdout + res_bad_base.stderr)

    def test_expected_failures_cli_fails_closed_on_missing_or_invalid_args(self):
        for args in ((), ("--bogus",), ("--base", "main"), ("--tree", os.path.join(self.dir, "missing"))):
            with self.subTest(args=args):
                res = self._run_cli("expected_failures.py", *args)
                self.assertEqual(res.returncode, 2, (args, res.stdout, res.stderr))
                self.assertTrue(res.stderr.strip(), (args, res.stdout, res.stderr))

    def test_expected_failures_cli_checks_files_and_base_vs_tree(self):
        tree = self.make_repo(
            with_web=True,
            py_files={f"{suite.TESTS}/test_m.py": _py_mark_src("M", "test_one", "packages/spine/writer.py")},
            web_files={"web/src/m.test.tsx": _web_mark_src("web one", "web/src/session.ts")},
        )
        res_tree = self._run_cli("expected_failures.py", "--tree", tree)
        self.assertEqual(res_tree.returncode, 0, res_tree.stdout + res_tree.stderr)
        self.assertIn("python", res_tree.stdout.lower())
        self.assertIn("web", res_tree.stdout.lower())

        res_cmp = self._run_cli("expected_failures.py", "--tree", tree, "--base", "main")
        self.assertEqual(res_cmp.returncode, 0, res_cmp.stdout + res_cmp.stderr)

        _put(tree, "web/src/m2.test.tsx", _web_mark_src("web two", "web/src/session.ts"))
        res_bad = self._run_cli("expected_failures.py", "--tree", tree, "--base", "main")
        self.assertEqual(res_bad.returncode, 1, res_bad.stdout + res_bad.stderr)
        self.assertIn("web/src/m2.test.tsx > web two", res_bad.stdout + res_bad.stderr)

        res_file_ok = self._run_cli("expected_failures.py", os.path.join(tree, "web/src/m.test.tsx"))
        self.assertEqual(res_file_ok.returncode, 0, res_file_ok.stdout + res_file_ok.stderr)
        bad_py = _put(
            self.dir,
            "test_bad.py",
            "import unittest\nclass T(unittest.TestCase):\n  def test_x(self):\n    'EXPECTED_FAILURE: only cond'\n",
        )
        res_file_bad = self._run_cli("expected_failures.py", bad_py)
        self.assertEqual(res_file_bad.returncode, 1, res_file_bad.stdout + res_file_bad.stderr)

        res_bad_base = self._run_cli("expected_failures.py", "--tree", tree, "--base", "0" * 40)
        self.assertEqual(res_bad_base.returncode, 2, res_bad_base.stdout + res_bad_base.stderr)


    def test_scan_cli_changes_and_message_modes(self):
        tree = self.make_repo(with_web=False)
        _put(tree, "dirty.txt", f"token={KEY}\n")
        _put(tree, "clean.txt", "ok\n")
        changes_ok = _put(self.dir, "ok.tsv", "A\tclean.txt\n")
        changes_bad = _put(self.dir, "bad.tsv", "A\tdirty.txt\n")
        changes_malformed = _put(self.dir, "malformed.tsv", "not-a-tsv-line\n")

        self.assertEqual(self._run_cli("scan.py", "--tree", tree, "--changes", changes_ok).returncode, 0)
        res_bad = self._run_cli("scan.py", "--tree", tree, "--changes", changes_bad)
        self.assertEqual(res_bad.returncode, 1, res_bad.stdout + res_bad.stderr)
        self.assertIn("dirty.txt:1", res_bad.stdout)
        self.assertNotIn(KEY, res_bad.stdout + res_bad.stderr)

        res_mal = self._run_cli("scan.py", "--tree", tree, "--changes", changes_malformed)
        self.assertEqual(res_mal.returncode, 2, res_mal.stdout + res_mal.stderr)

        res_msg = self._run_cli("scan.py", "--message", f"bad commit {KEY}")
        self.assertEqual(res_msg.returncode, 1, res_msg.stdout + res_msg.stderr)
        self.assertIn("commit message 1:1", res_msg.stdout)
        self.assertNotIn(KEY, res_msg.stdout + res_msg.stderr)

    def test_expected_failures_cli_on_real_tree_matches_live_readers(self):
        res = self._run_cli("expected_failures.py", "--tree", ROOT, cwd=ROOT)
        self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
        m = re.search(r"python[^0-9]*(\d+).*web[^0-9]*(\d+)", res.stdout, re.I)
        self.assertIsNotNone(m, res.stdout)
        self.assertGreaterEqual(int(m.group(1)), 0)
        self.assertGreaterEqual(int(m.group(2)), 0)

    def test_expected_failures_cli_rejects_empty_flag_values(self):
        tree = self.make_repo(with_web=True)
        _put(tree, "web/src/new.test.tsx", _web_mark_src("sneaked", "web/src/session.ts"))
        clean = _put(self.dir, "clean_only.py", PY_PASSING)
        link_py = os.path.join(self.dir, "link_test.py")
        os.symlink(clean, link_py)
        for args in (
            ("--tree", tree, "--base", ""),
            ("--tree", tree, "--base", "   "),
            ("--tree", "", clean),
            ("--tree", tree, "--base", "main", "--history", ""),
            ("--tree", tree, "--base", "main", "--base-tests", ""),
            ("",),
            (link_py,),
        ):
            with self.subTest(args=args):
                res = self._run_cli("expected_failures.py", *args)
                self.assertEqual(res.returncode, 2, (args, res.returncode, res.stdout, res.stderr))
                self.assertTrue(res.stderr.strip(), (args, res.stdout, res.stderr))

    def test_expected_failures_cli_file_label_prefers_innermost_repo_root(self):
        good_web = _put(
            self.dir,
            "packages/outer/web/src/good.test.tsx",
            _web_mark_src("inner web", "web/src/session.ts"),
        )
        bad_web = _put(
            self.dir,
            "packages/outer/web/src/bad.attack.ts",
            "// EXPECTED_FAILURE: wrong suffix\n// EXPECTED_FAILURE_PATH: web/src/session.ts\n",
        )
        bad_py = _put(
            self.dir,
            "web/outer/packages/spine/tests/test_inner_bad.py",
            "import unittest\nclass T(unittest.TestCase):\n  def test_x(self):\n    'EXPECTED_FAILURE: missing'\n",
        )
        res_ok = self._run_cli("expected_failures.py", good_web)
        self.assertEqual(res_ok.returncode, 0, res_ok.stdout + res_ok.stderr)

        res_bad_web = self._run_cli("expected_failures.py", bad_web)
        self.assertEqual(res_bad_web.returncode, 1, res_bad_web.stdout + res_bad_web.stderr)
        self.assertIn("web/src/bad.attack.ts:", res_bad_web.stderr)
        self.assertNotIn("packages/outer/web/src/", res_bad_web.stderr)

        res_bad_py = self._run_cli("expected_failures.py", bad_py)
        self.assertEqual(res_bad_py.returncode, 1, res_bad_py.stdout + res_bad_py.stderr)
        self.assertIn("packages.spine.tests.test_inner_bad.T.test_x:", res_bad_py.stderr)
        self.assertNotIn("web.outer.", res_bad_py.stderr)

    def test_scan_cli_rejects_empty_flag_values(self):
        tree = self.make_repo(with_web=False)
        _put(tree, "leaked.txt", f"key={KEY}\n")
        _put(tree, "clean.txt", "ok\n")
        clean_file = _put(self.dir, "standalone_clean.txt", "ok\n")
        for args in (
            ("--tree", tree, "--base", "", "clean.txt"),
            ("--tree", tree, "--base", "   ", "clean.txt"),
            ("--tree", tree, "--changes", "", "clean.txt"),
            ("--tree", "", clean_file),
            ("--base", "", "--message", "clean"),
            ("",),
        ):
            with self.subTest(args=args):
                res = self._run_cli("scan.py", *args)
                self.assertEqual(res.returncode, 2, (args, res.returncode, res.stdout, res.stderr))
                self.assertTrue(res.stderr.strip(), (args, res.stdout, res.stderr))

    def test_scan_cli_changes_scans_rename_and_copy_and_rejects_malformed(self):
        ghp_key = "ghp_" + "A1b2C3d4E5" * 3
        tree = self.make_repo(with_web=False)
        _put(tree, "old_clean.txt", "ok\n")
        _put(tree, "clean.txt", "ok\n")
        _put(tree, "new_secret.txt", f"token={ghp_key}\n")
        for line in ("R100\told_clean.txt\tnew_secret.txt\n", "C100\told_clean.txt\tnew_secret.txt\n"):
            with self.subTest(line=line):
                tsv = _put(self.dir, "rc.tsv", line)
                res = self._run_cli("scan.py", "--tree", tree, "--changes", tsv)
                self.assertEqual(res.returncode, 1, (res.returncode, res.stdout, res.stderr))
                self.assertIn("new_secret.txt:1", res.stdout)
                self.assertNotIn(ghp_key, res.stdout + res.stderr)

        tsv_old_key_name = _put(self.dir, "rename_old_key.tsv", f"R100\t{ghp_key}_old.txt\tclean.txt\n")
        res_old_key = self._run_cli("scan.py", "--tree", tree, "--changes", tsv_old_key_name)
        self.assertEqual(res_old_key.returncode, 1, res_old_key.stdout + res_old_key.stderr)
        self.assertIn("key shape in a path name", res_old_key.stdout)
        self.assertNotIn(ghp_key, res_old_key.stdout + res_old_key.stderr)

        tsv_numstat = _put(self.dir, "numstat.tsv", "M\tclean.txt\t1\t0\n")
        self.assertEqual(self._run_cli("scan.py", "--tree", tree, "--changes", tsv_numstat).returncode, 0)

        for bad_line in ("M\tclean.txt\textra_column\n", "R100\tclean.txt\n", "Z\tclean.txt\n"):
            with self.subTest(bad_line=bad_line):
                tsv_bad = _put(self.dir, "malformed3.tsv", bad_line)
                res_bad = self._run_cli("scan.py", "--tree", tree, "--changes", tsv_bad)
                self.assertEqual(res_bad.returncode, 2, (bad_line, res_bad.returncode, res_bad.stdout, res_bad.stderr))

    def test_scan_cli_redacts_key_filenames_and_refuses_positional_symlinks(self):
        ghp_key = "ghp_" + "A1b2C3d4E5" * 3
        name_only = _put(self.dir, f"{ghp_key}.txt", "clean content\n")
        res_name = self._run_cli("scan.py", name_only)
        self.assertEqual(res_name.returncode, 1, res_name.stdout + res_name.stderr)
        self.assertIn("key shape in a path name", res_name.stdout)
        self.assertNotIn(ghp_key, res_name.stdout + res_name.stderr)

        both = _put(self.dir, f"{ghp_key}_both.txt", f"token={KEY}\n")
        res_both = self._run_cli("scan.py", both)
        self.assertEqual(res_both.returncode, 1, res_both.stdout + res_both.stderr)
        self.assertNotIn(ghp_key, res_both.stdout + res_both.stderr)
        self.assertNotIn(KEY, res_both.stdout + res_both.stderr)

        res_missing = self._run_cli("scan.py", os.path.join(self.dir, f"{ghp_key}_missing.txt"))
        self.assertEqual(res_missing.returncode, 2, res_missing.stdout + res_missing.stderr)
        self.assertNotIn(ghp_key, res_missing.stdout + res_missing.stderr)

        tree = self.make_repo(with_web=False)
        _put(tree, "clean.txt", "ok\n")
        _put(tree, f"{ghp_key}_tree.txt", "clean\n")
        res_tree_key = self._run_cli("scan.py", "--tree", tree, f"{ghp_key}_tree.txt")
        self.assertEqual(res_tree_key.returncode, 1, res_tree_key.stdout + res_tree_key.stderr)
        self.assertNotIn(ghp_key, res_tree_key.stdout + res_tree_key.stderr)

        standalone_link = os.path.join(self.dir, "standalone_link.txt")
        os.symlink(_put(self.dir, "target.txt", f"secret={KEY}\n"), standalone_link)
        res_link = self._run_cli("scan.py", standalone_link)
        self.assertEqual(res_link.returncode, 2, res_link.stdout + res_link.stderr)

        tree_link = os.path.join(tree, "tree_link.txt")
        os.symlink(os.path.join(tree, "clean.txt"), tree_link)
        res_tree_link = self._run_cli("scan.py", "--tree", tree, "tree_link.txt")
        self.assertEqual(res_tree_link.returncode, 2, res_tree_link.stdout + res_tree_link.stderr)

    def test_scan_cli_changes_confines_paths_respects_his_and_redacts_oserror(self):
        outside = _put(self.dir, "outside_secret.txt", f"token={KEY}\n")
        outside_dir = os.path.dirname(outside)
        tree = self.make_repo(with_web=False)
        _put(tree, "clean.txt", "ok\n")
        _put(tree, "worksheets/clean.md", "ok\n")
        os.symlink(outside_dir, os.path.join(tree, "sym_dir"))
        os.symlink(os.path.join(tree, "clean.txt"), os.path.join(tree, "in_tree_link.txt"))

        for bad_line in (
            f"A\t{outside}\n",
            "A\t../outside_secret.txt\n",
            "D\t../outside_secret.txt\n",
            "A\tsym_dir/outside_secret.txt\n",
            "R100\tclean.txt\t../outside_secret.txt\n",
        ):
            with self.subTest(bad_line=bad_line):
                tsv = _put(self.dir, "escape.tsv", bad_line)
                res = self._run_cli("scan.py", "--tree", tree, "--changes", tsv)
                self.assertEqual(res.returncode, 2, (bad_line, res.returncode, res.stdout, res.stderr))
                self.assertNotIn(KEY, res.stdout + res.stderr)

        link_tsv = _put(self.dir, "link.tsv", "A\tin_tree_link.txt\n")
        self.assertEqual(self._run_cli("scan.py", "--tree", tree, "--changes", link_tsv).returncode, 0)

        # Founder-private WALL-FOUNDER paths must be left unopened under CLI --base and --changes
        _put(tree, "sheets/secret.md", f"token={KEY}\n")
        _put(tree, "x/THE_DOSSIER.md", f"token={KEY}\n")
        _put(tree, "web/.env.local", f"token={KEY}\n")
        res_base_his = self._run_cli("scan.py", "--tree", tree, "--base", "main")
        self.assertEqual(res_base_his.returncode, 0, res_base_his.stdout + res_base_his.stderr)
        his_tsv = _put(self.dir, "his.tsv", "A\tsheets/secret.md\nA\tx/THE_DOSSIER.md\nA\tweb/.env.local\n")
        res_chg_his = self._run_cli("scan.py", "--tree", tree, "--changes", his_tsv)
        self.assertEqual(res_chg_his.returncode, 0, res_chg_his.stdout + res_chg_his.stderr)

        # Non-walled sibling folder still fails on key
        _put(tree, "worksheets/leaked.md", f"token={KEY}\n")
        res_non_walled = self._run_cli("scan.py", "--tree", tree, "--base", "main")
        self.assertEqual(res_non_walled.returncode, 1, res_non_walled.stdout + res_non_walled.stderr)
        self.assertIn("worksheets/leaked.md:1", res_non_walled.stdout)

        # OSError from open() on key-named file must never leak literal key on stderr
        locked_name = f"{KEY}_locked.txt"
        locked = _put(self.dir, locked_name, "ok\n")
        tree_locked = _put(tree, locked_name, "ok\n")
        os.chmod(locked, 0o000)
        os.chmod(tree_locked, 0o000)
        self.addCleanup(lambda: (os.path.exists(locked) and os.chmod(locked, 0o644),
                                 os.path.exists(tree_locked) and os.chmod(tree_locked, 0o644)))
        if os.geteuid() != 0:
            res_locked_pos = self._run_cli("scan.py", locked)
            self.assertEqual(res_locked_pos.returncode, 2, res_locked_pos.stdout + res_locked_pos.stderr)
            self.assertNotIn(KEY, res_locked_pos.stdout + res_locked_pos.stderr)

            locked_tsv = _put(self.dir, "locked.tsv", f"A\t{locked_name}\n")
            res_locked_chg = self._run_cli("scan.py", "--tree", tree, "--changes", locked_tsv)
            self.assertEqual(res_locked_chg.returncode, 2, res_locked_chg.stdout + res_locked_chg.stderr)
            self.assertNotIn(KEY, res_locked_chg.stdout + res_locked_chg.stderr)


class WebMarksCoreAndCasesTests(CeilingRepoMixin, unittest.TestCase):
    def test_web_each_case_expansion_fails_and_swap_tracks_total_cases(self):
        tree = self.make_repo(
            with_web=True,
            web_files={
                "web/src/each.test.tsx": (
                    "// EXPECTED_FAILURE: parameterized row fails\n"
                    "// EXPECTED_FAILURE_PATH: web/src/session.ts\n"
                    "it.fails.each(['a'])('row %s', () => { throw new Error('fictional') })\n"
                ),
            },
        )
        # Expanding 1 case -> 5 cases in same test ID must FAIL (5 > base 1)
        _put(
            tree,
            "web/src/each.test.tsx",
            "// EXPECTED_FAILURE: parameterized row fails\n"
            "// EXPECTED_FAILURE_PATH: web/src/session.ts\n"
            "it.fails.each(['a', 'b', 'c', 'd', 'e'])('row %s', () => { throw new Error('fictional') })\n",
        )
        code, checks, output = self.run_fast(tree)
        self.assertEqual(code, 1, output)
        self.assertEqual(checks["expected failures"], "FAIL", output)
        self.assertIn(r"5 \x3e base 1", output)

        # Waiving the 5-case expansion passes (waives 4 gained cases)
        _put(
            tree,
            WAIVER_FILE,
            '[[waivers]]\nid = "web/src/each.test.tsx > row %s"\nkind = "web"\nreason = "waive expanded table"\n',
        )
        code_w, checks_w, out_w = self.run_fast(tree)
        self.assertEqual(code_w, 0, out_w)
        self.assertEqual(checks_w["expected failures"], "ok", out_w)
        self.assertIn("web 5/1 (waived: python 0, web 4)", out_w)

        # Trading 1-of-2 cases for 2 single marks preserves total 2 == 2 -> PASS
        tree2 = self.make_repo(
            with_web=True,
            subdir="tree2",
            web_files={
                "web/src/each2.test.tsx": (
                    "// EXPECTED_FAILURE: parameterized 2 rows\n"
                    "// EXPECTED_FAILURE_PATH: web/src/session.ts\n"
                    "it.fails.each(['a', 'b'])('row %s', () => { throw new Error('fictional') })\n"
                ),
            },
        )
        _put(tree2, "web/src/each2.test.tsx", WEB_PASSING)
        _put(
            tree2,
            "web/src/split.test.tsx",
            _web_mark_src("one", "web/src/session.ts") + _web_mark_src("two", "web/src/session.ts"),
        )
        code2, checks2, out2 = self.run_fast(tree2)
        self.assertEqual(code2, 0, out2)
        self.assertEqual(checks2["expected failures"], "ok", out2)
        self.assertIn("web 2/2", out2)

    def test_product_web_marks_edit_cannot_bypass_trusted_road_web_marks(self):
        tree = self.make_repo(with_web=True)
        # Candidate modifies packages/spine/tests/web_marks.py to a stub returning no marks/refusals
        _put(
            tree,
            "packages/spine/tests/web_marks.py",
            "from typing import NamedTuple\n"
            "class Census(NamedTuple): files: tuple = (); tests: int = 0; marks: dict = {}; refusals: tuple = (); registrations: tuple = ()\n"
            "def census(*a, **k): return Census()\n"
            "def read_marks(*a, **k): return {}\n"
            "def read_mark_records(*a, **k): return {}\n",
        )
        _put(tree, "web/src/sneaky.test.tsx", _web_mark_src("sneaky fail", "web/src/session.ts"))
        code, checks, output = self.run_fast(tree)
        self.assertEqual(code, 1, output)
        self.assertEqual(checks["expected failures"], "FAIL", output)
        self.assertIn(r"web/src/sneaky.test.tsx \x3e sneaky fail", output)

        import web_marks as road_wm
        self.assertEqual(os.path.realpath(expected_failures._load_web_marks().__file__), os.path.realpath(road_wm.__file__))
        self.assertTrue(road_wm.__file__.startswith(HERE + os.sep))
        res_shim = subprocess.run(
            [
                sys.executable,
                "-c",
                "from packages.spine.tests import web_marks as shim_wm; "
                "from road import web_marks as rwm; "
                "assert shim_wm.census is rwm.census; "
                "assert shim_wm.read_marks is rwm.read_marks",
            ],
            cwd=ROOT,
            capture_output=True,
            text=True,
            env=_own_env(),
        )
        self.assertEqual(res_shim.returncode, 0, res_shim.stdout + res_shim.stderr)

    def test_web_census_and_expected_failures_skip_founder_private_paths(self):
        tree = self.make_repo(with_web=True)
        # Founder-walled files under web/ with hiding forms must not be opened or refused
        _put(tree, "web/.env.local.ts", "it.skip('walled hidden env', () => {})\n")
        _put(tree, "web/src/DOSSIER_secret.test.tsx", "it.skip('walled dossier hidden', () => {})\n")
        code, checks, output = self.run_fast(tree)
        self.assertEqual(code, 0, output)
        self.assertEqual(checks["expected failures"], "ok", output)

        import web_marks as road_wm
        node_mods = os.path.join(ROOT, "web", "node_modules")
        pm = tier.load_map()
        c_priv = road_wm.census(
            tree, node_modules=node_mods, is_private=lambda p: tier.classify(p, pm)[0] == "WALL-FOUNDER"
        )
        self.assertEqual(c_priv.refusals, ())
        c_pub = road_wm.census(tree, node_modules=node_mods)
        self.assertTrue(c_pub.refusals)


if __name__ == "__main__":
    unittest.main()
