#!/usr/bin/env python3
"""road/test_checks.py: tests of road/check-fast, road/suite.py, road/scan.py, road/codeowners.py,
road/attack_status.py, road/decide.py, road/clone-for-agents, and of the workflow files as text. No network;
small git repositories and small trees in a temporary folder.     python3 road/test_checks.py"""
import contextlib, importlib.machinery, importlib.util, io, json, os, re, shutil, subprocess, sys, tempfile, textwrap, tomllib, types, unittest
from unittest.mock import mock_open, patch

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import attack_status, codeowners, decide, scan, suite, tier, weekly  # noqa: E402

_loader = importlib.machinery.SourceFileLoader("check_fast", os.path.join(HERE, "check-fast"))
fast = importlib.util.module_from_spec(importlib.util.spec_from_loader("check_fast", _loader))
_loader.exec_module(fast)

KEY = "AK" + "IA" + "ABCDEFGHIJKLMNOP"  # a key shape, never written whole
SHA = "0123456789abcdef0123456789abcdef01234567"
OTHER = "f" * 40  # an older commit of the same pull request
ANY, NOBODY, BOT = ("", True), ("", False), ("reviewer-bot", False)  # the three states of road/attack_identity.toml


def status(state, words="d", creator="someone", commit=SHA, context="attack"):
    """One entry of GitHub's list of a commit's statuses."""
    return {"context": context, "state": state, "description": words, "creator": {"login": creator},
            "url": f"https://api.github.com/repos/o/r/statuses/{commit}"}


def approval(state, words="approved by an approver", creator="someone", commit=SHA):
    """One entry of that list from road/approval_status.py (#959)."""
    return status(state, words, creator, commit, "approval")


def put(root, rel, text=""):
    path = os.path.join(root, rel)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(text)
    return path


def own_env():
    """The environment of a git command a test runs on a repository it made itself: the surrounding one without
    GIT_NO_LAZY_FETCH. A test's own partial clone of its own `file://` origin must be able to fill its work tree,
    whatever guard the session that runs the tests is under."""
    return {k: v for k, v in os.environ.items() if k != "GIT_NO_LAZY_FETCH"}


def git(repo, *args):
    return subprocess.run(["git", "-C", repo, "-c", "user.name=t", "-c", "user.email=t@example.edu",
                           "-c", "core.hooksPath=/dev/null", "-c", "commit.gpgsign=false", *args],
                          capture_output=True, text=True, check=True, env=own_env()).stdout.strip()


def road_copy(folder, since, widen_after=2, narrow_for=2):
    """A copy of the road's deciding programs whose map starts trust at `since` with small numbers, to run as a
    real process. -> the copy's folder."""
    road = os.path.join(folder, "road")
    os.makedirs(road)
    for name in ("tier.py", "trust.py", "decide.py", "attack_status.py", "approval_status.py", "scan.py", "codeowners.py",
                 "attack_identity.toml", "approval_identity.toml"):
        if os.path.exists(os.path.join(HERE, name)):  # (before #959's code exists the copy is the old road's)
            shutil.copy(os.path.join(HERE, name), road)
    with open(os.path.join(HERE, "path_map.toml"), encoding="utf-8") as fh:
        text = fh.read()
    trust = tier.load_map()["trust"]
    for old, new in (("widening = false", "widening = true"),  # the ladder is driven with its switch on
                     (f'since = "{trust["since"]}"', f'since = "{since}"'),
                     (f'widen_after = {trust["widen_after"]}', f"widen_after = {widen_after}"),
                     (f'narrow_for = {trust["narrow_for"]}', f"narrow_for = {narrow_for}")):
        assert text.count(old) == 1, old
        text = text.replace(old, new)
    put(road, "path_map.toml", text)
    return road


def commit(repo, message, **files):
    """Write the files (a name's `__` is a `/`), commit everything, -> the commit."""
    for name, text in files.items():
        put(repo, name, text)
    git(repo, "add", "-A"); git(repo, "commit", "-qm", message)
    return git(repo, "rev-parse", "HEAD")


def a_path_of(n, name=255):
    """A relative path of exactly n bytes: names of `name` bytes, the last one ending in `.md`."""
    segs, left = [], n
    while left > name:
        segs.append("b" * name); left -= name + 1
    if left < 4:
        k = 4 - left; segs[-1] = segs[-1][:-k]; left += k
    return "/".join(segs + ["c" * (left - 3) + ".md"])


class Tmp(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.dir = os.path.realpath(self._tmp.name)


class Suite(Tmp):
    def make(self, **files):
        for name, text in files.items():
            put(self.dir, f"{suite.TESTS}/{name}.py", textwrap.dedent(text))
        return self.dir

    def test_a_module_has_no_database_unless_db_util_is_among_its_imports_at_any_remove(self):
        tree = self.make(
            db_util="def start_db(): pass\n",
            helper="from packages.spine.tests import db_util\n",
            plain_helper="X = 1\n",
            test_direct="from packages.spine.tests import db_util\n",
            test_from="from packages.spine.tests.db_util import start_db\n",
            test_dotted="import packages.spine.tests.db_util as d\n",
            test_relative="from . import db_util\n",
            test_inherits="from packages.spine.tests.test_direct import Base\n",
            test_through_helper="from packages.spine.tests import helper\n",
            test_inside_a_function="def f():\n    from packages.spine.tests import helper\n",
            test_clean="import os\nfrom packages.spine.tests import plain_helper\n",
            test_names_it_in_words="'''says db_util and start_db() in a string only'''\n",
            test_loop_a="from packages.spine.tests import test_loop_b\n",
            test_loop_b="from packages.spine.tests import test_loop_a\n")
        self.assertEqual(suite.no_database(tree),
                         ["test_clean", "test_loop_a", "test_loop_b", "test_names_it_in_words"])
        self.assertEqual(len(suite.discover(tree)), 11)

    def test_discovery_refuses_tests_the_flat_glob_cannot_see(self):
        tree = self.make(test_a="")
        put(tree, f"{suite.TESTS}/__init__.py", "'''a guard, no test'''\nimport socket\n")
        self.assertEqual(suite.discover(tree), ["test_a"])
        put(tree, f"{suite.TESTS}/deeper/__init__.py")
        self.assertRaises(SystemExit, suite.discover, tree)
        os.remove(os.path.join(tree, suite.TESTS, "deeper", "__init__.py"))
        for hidden in ("def load_tests(*a): pass\n", "load_tests = None\n", "class T:\n    def test_x(self): pass\n"):
            put(tree, f"{suite.TESTS}/__init__.py", hidden)
            self.assertRaises(SystemExit, suite.discover, tree)

    def test_the_deal_is_longest_first_to_the_lightest_and_a_module_without_a_weight_goes_to_the_lightest(self):
        weights = {"a": 100.0, "b": 60.0, "c": 50.0, "d": 5.0}
        self.assertEqual(suite.deal(list("dcba"), weights, 2), [["a", "d"], ["b", "c"]])
        self.assertEqual(suite.deal(["new"] + list("abcd"), weights, 2), [["a", "d", "new"], ["b", "c"]])
        self.assertEqual(suite.deal(list("abc") + ["new"], weights, 2), [["a", "new"], ["b", "c"]])
        self.assertEqual(suite.deal(["x", "y"], {}, 3), [["x"], ["y"], []])
        groups = suite.deal(list("abcd"), weights, 3)
        self.assertEqual(sorted(m for g in groups for m in g), list("abcd"))  # each module exactly once

    def test_the_real_tree_eight_groups_hold_every_module_once_and_the_slowest_is_the_heaviest_module(self):
        modules, weights = suite.discover(ROOT), suite.read_weights()
        groups = suite.deal(modules, weights, 8)
        self.assertEqual(sorted(m for g in groups for m in g), modules)
        loads = [sum(weights.get(m, 0) for m in g) for g in groups]
        self.assertAlmostEqual(max(loads), max(max(weights.values()), sum(weights[m] for m in modules if m in weights) / 8),
                               delta=5)
        # test_pii starts a database in one class; test_fictional_register is the fictional-data scanner
        self.assertEqual(suite.no_database(ROOT, ["test_pii", "test_fictional_register"]), ["test_fictional_register"])

    def test_the_weights_file_is_what_its_program_writes(self):
        with open(suite.WEIGHTS, encoding="utf-8") as fh:
            checked_in = fh.read()
        real, suite.WEIGHTS = suite.WEIGHTS, put(self.dir, "w.tsv", checked_in)
        self.addCleanup(setattr, suite, "WEIGHTS", real)
        log = put(self.dir, "job.log", f"2026 suite 3 of 8\t{suite.MARK}\ttest_new\t4.0\t2\n{suite.MARK}\ttest_new\t6.0\t2\n")
        with contextlib.redirect_stdout(io.StringIO()):
            suite.cmd_weights(None, [])
            with open(suite.WEIGHTS, encoding="utf-8") as fh:
                self.assertEqual(fh.read(), checked_in)
            suite.cmd_weights(None, [log])
        self.assertEqual(suite.read_weights()["test_new"], 5.0)  # the mean of its two measurements
        self.assertEqual(len(suite.read_weights()), len(checked_in.splitlines()) - 2 + 1)

    def test_a_group_runs_in_one_process_and_every_module_is_timed(self):
        tree = self.make(
            test_slow="""
                import time, unittest
                class A(unittest.TestCase):
                    @classmethod
                    def setUpClass(cls): time.sleep(0.3)
                    def test_one(self):
                        '''a docstring changes what unittest prints'''
                    def test_two(self): pass
                """,
            test_quick="""
                import os, unittest
                class B(unittest.TestCase):
                    def test_worker(self): self.assertEqual(os.environ["SPINE_TEST_WORKER"], "7")
                """)
        code, ran, per, kept = suite.run_group(tree, ["test_slow", "test_quick"], worker=7, echo=None)
        self.assertEqual((code, ran, per["test_slow"][1], per["test_quick"][1]), (0, 3, 2, 1))
        self.assertGreater(per["test_slow"][0], 0.25)
        self.assertLess(per["test_quick"][0], 0.25)
        self.make(test_red="import unittest\nclass C(unittest.TestCase):\n    def test_no(self): self.fail('x')\n")
        code, ran, _per, kept = suite.run_group(tree, ["test_red"], echo=None)
        self.assertNotEqual(code, 0)
        self.assertTrue(any(line.startswith("FAIL: test_no") for line in kept))
        real, suite.WEIGHTS = suite.WEIGHTS, put(self.dir, "w.tsv", "test_slow\t9.0\ntest_red\t5.0\ntest_quick\t1.0\n")
        self.addCleanup(setattr, suite, "WEIGHTS", real)
        with contextlib.redirect_stdout(io.StringIO()) as out:
            self.assertEqual(suite.cmd_run(tree, "1/1", workers=2), 1)  # a red module fails its job
        said = out.getvalue()
        self.assertIn("process 1 of 2: 1 modules: test_slow", said)       # two processes at once, each its own worker
        self.assertIn("process 2 of 2: 2 modules: test_red test_quick", said)
        self.assertIn("[2] FAIL: test_no", said)
        self.assertIn(f"{suite.MARK}\ttest_quick\t", said)
        self.assertIn("exits=0,1 FAIL", said)
        self.assertNotIn("test_worker (packages.spine.tests.test_quick.B.test_worker) ... ok", said)  # its worker is 2, not 7
        with contextlib.redirect_stdout(io.StringIO()) as out:
            self.assertEqual(suite.cmd_run(tree, "1/3", workers=1), 0)        # test_slow alone: green
        self.assertRaises(SystemExit, suite.cmd_run, tree, "4/4", 1)          # four groups, three modules: nothing to run
        self.assertRaises(SystemExit, suite.job, "9/8")
        self.assertRaises(SystemExit, suite.job, "0/8")

    def test_every_module_is_in_exactly_one_process_of_exactly_one_job(self):
        modules, weights = suite.discover(ROOT), suite.read_weights()
        for n, workers in ((8, 2), (8, 1), (3, 4)):
            jobs = [suite.job_groups(modules, weights, k, n, workers) for k in range(1, n + 1)]  # as cmd_run takes them
            self.assertEqual(sorted(m for j in jobs for g in j for m in g), modules, (n, workers))
            self.assertTrue(all(len(j) == workers for j in jobs))

    def test_the_database_image_is_read_from_the_test_helper(self):
        actual = suite.image(ROOT)
        self.assertRegex(actual, r"^pgvector/pgvector:pg18@sha256:[0-9a-f]{64}$")
        references = subprocess.check_output(
            [sys.executable, "-c", "from db.apply_harness import IMAGE; from packages.spine.tests import db_util; "
             "print(IMAGE); print(db_util.IMAGE)"], cwd=ROOT, text=True,
        ).splitlines()
        self.assertEqual(references, [actual, actual])
        tree = self.make(db_util='import os\nOTHER = "x"\nIMAGE = "example/pg:9"\n\ndef f():\n    IMAGE = "inner"\n')
        self.assertEqual(suite.image(tree), "example/pg:9")
        with contextlib.redirect_stdout(io.StringIO()) as out:
            self.assertEqual(suite.main(["image", "--tree", tree]), 0)
        self.assertEqual(out.getvalue(), "example/pg:9\n")
        self.make(db_util='IMAGE = os.environ["X"]\n')
        self.assertRaises(SystemExit, suite.image, tree)

    def test_fixed_runs_the_oracles_other_rows_and_refuses_a_gate_check_the_groups_do_not_run(self):
        tree = self.make(test_a="")
        oracle = ("GATES = [('canon-pins', 'false'), ('spine-statespec', 'false'), ('db-apply', {cmd!r})]\n"
                  "GATE_CHECKS = [('one', 'python3 -m unittest packages.spine.tests.{mod}'), ('waived', '<owed>')]\n"
                  "GATE_CHECK_WAIVERS = {{'waived': 'dated'}}\n")
        for cmd, mod, want in (("true", "test_a", 0), ("false", "test_a", 1), ("true", "test_gone", 1)):
            put(tree, "evals/run_evals.py", oracle.format(cmd=cmd, mod=mod))
            with contextlib.redirect_stdout(io.StringIO()):
                self.assertEqual(suite.cmd_fixed(tree), want, (cmd, mod))


class Scan(Tmp):
    def test_a_key_shape_is_found_by_file_and_line_and_never_shown(self):
        put(self.dir, "a/b.txt", f"one\ntoken = {KEY}\n")
        put(self.dir, "clean.txt", "nothing here\n")
        found = scan.scan_change(self.dir, [("M", "a/b.txt"), ("A", "clean.txt"), ("D", "gone.txt")],
                                 ["a message", f"a message with {KEY}"])
        self.assertEqual(found, ["key shape at a/b.txt:2", "key shape at commit message 2:1"])
        self.assertNotIn(KEY, " ".join(found))

    def test_a_file_open_error_is_a_scan_finding(self):
        put(self.dir, "notes.txt", "fictional notes\n")
        changes = [("M", "notes.txt")]
        with patch.object(scan, "open", create=True, side_effect=PermissionError("fictional open error")):
            self.assertEqual(scan.scan_change(self.dir, changes),
                             ["could not read file contents (changed path 1 of 1)"])
        with patch.object(scan, "open", create=True, side_effect=RuntimeError("fictional program error")):
            with self.assertRaisesRegex(RuntimeError, "fictional program error"):
                scan.scan_change(self.dir, changes)

    def test_only_a_path_the_caller_calls_his_is_left_unopened(self):
        put(self.dir, "sheets/x.md", KEY)
        for path in ("sheets/x.md", "exchange/founder-lane/q.md", "x/THE_DOSSIER.md", "a\nsheets/x"):
            self.assertEqual(scan.scan_change(self.dir, [("M", path)], (), lambda p: True), [], path)  # his: nothing at all
        # with nobody's word for it, a name decides nothing: the file is opened like any other
        self.assertEqual(scan.scan_change(self.dir, [("M", "sheets/x.md")]), ["key shape at sheets/x.md:1"])
        self.assertEqual(scan.scan_change(self.dir, [("M", "sheets/x.md"), ("M", "sheets/y.md")], (), lambda p: p.endswith("x.md")), [])
        for path in ("tab\there", "a\nsheets/x", "sheets/a\x7fb"):
            self.assertEqual(scan.scan_change(self.dir, [("A", path)]), ["control character in a path name (changed path 1 of 1)"])
        self.assertEqual(scan.scan_change(self.dir, [("M", "worksheets/x.md"), ("M", "docs/env.md")]), [])
        self.assertFalse(hasattr(scan, "walled") or hasattr(scan, "WALLED"))  # no rule here reads a wall from a name

    def test_a_link_is_not_followed(self):
        put(self.dir, "real.txt", KEY)
        os.symlink("real.txt", os.path.join(self.dir, "link.txt"))
        self.assertEqual(scan.scan_change(self.dir, [("A", "link.txt")]), [])

    def test_a_link_target_is_scanned_without_following_the_link(self):
        account = "fictional-home" + "-case-475"
        windows_separator = chr(92)
        cure = " (use a relative path or an environment variable)"
        targets = (
            ("macOS", "/".join(("", "Users", account, "notes.txt")), "home-directory path"),
            ("Linux", "/".join(("", "home", account, "notes.txt")), "home-directory path"),
            ("Windows", windows_separator.join(("C:", "Users", account, "notes.txt")), "home-directory path"),
            ("key", f"secrets/{KEY}/notes.txt", "key shape"),
        )
        for kind, target, expected_class in targets:
            with self.subTest(kind=kind):
                rel = f"links/{kind}.link"
                os.makedirs(os.path.join(self.dir, "links"), exist_ok=True)
                os.symlink(target, os.path.join(self.dir, rel))
                found = scan.scan_change(self.dir, [("A", rel)])
                joined = " ".join(found)
                self.assertNotIn(account, joined)
                self.assertNotIn(KEY, joined)
                expected = (f"home-directory path at the link target of {rel!r}:1{cure}"
                            if expected_class == "home-directory path"
                            else f"key shape at the link target of {rel!r}:1")
                self.assertEqual(found, [expected])
        # Control character in a link target is also reported.
        ctrl_rel = "links/ctrl.link"
        os.symlink("notes\x07target", os.path.join(self.dir, ctrl_rel))
        self.assertEqual(scan.scan_change(self.dir, [("A", ctrl_rel)]),
                         [f"control character in the link target of {ctrl_rel!r}"])
        # When the link's own filename also holds a home path, both name and target redact the filename.
        bad_name = "/".join(("links", "path=", "Users", account, "l"))
        os.makedirs(os.path.join(self.dir, os.path.dirname(bad_name)), exist_ok=True)
        os.symlink("/".join(("", "Users", account, "notes.txt")), os.path.join(self.dir, bad_name))
        found = scan.scan_change(self.dir, [("A", bad_name)])
        self.assertNotIn(account, " ".join(found))
        self.assertEqual(found, [
            f"home-directory path at the name of changed path 1 of 1:1{cure}",
            f"home-directory path at the link target of changed path 1 of 1:1{cure}",
        ])
        # An OSError from os.readlink is a finding by changed-path ordinal.
        with patch.object(scan.os, "readlink", side_effect=PermissionError("fictional link error")):
            self.assertEqual(scan.scan_change(self.dir, [("A", "links/macOS.link")]),
                             ["could not read link target (changed path 1 of 1)"])

    def test_home_path_bypass_shapes_are_rejected_and_safe_controls_pass(self):
        account = "fictional-home" + "-case-475"
        runner = "libration-ci"
        bs = chr(92)
        cure = " (use a relative path or an environment variable)"
        bypasses = (
            # Dot-segmented POSIX and Windows user paths
            ("macOS dot seg", "/".join(("", "Users", ".", account, "notes.txt"))),
            ("macOS repeated dot seg", "/".join(("", "Users", ".", ".", account))),
            ("Linux dot seg", "/".join(("", "home", ".", account, "notes.txt"))),
            ("leading dot seg", "/".join(("", ".", "Users", account, "notes.txt"))),
            ("Windows dot seg", bs.join(("C:", "Users", ".", account, "notes.txt"))),
            ("Windows repeated dot seg", bs.join(("C:", "Users", ".", ".", account))),
            ("Windows forward dot seg", "/".join(("C:", "Users", ".", account))),
            ("Windows JSON dot seg", (bs * 2).join(("C:", "Users", ".", account))),
            ("Windows leading dot seg", bs.join(("C:", ".", "Users", account))),
            # file:// drive-letter and POSIX URIs
            ("file drive 3-slash", "/".join(("file://", "C:", "Users", account, "notes.txt"))),
            ("file localhost drive", "/".join(("file://localhost", "C:", "Users", account))),
            ("file drive 2-slash", "file://" + "/".join(("C:", "Users", account))),
            ("file pipe drive", "/".join(("file://", "C|", "Users", account))),
            ("file localhost pipe drive", "/".join(("file://localhost", "C|", "Users", account))),
            ("file drive backslash", "file:///" + bs.join(("C:", "Users", account))),
            ("file drive dot seg", "/".join(("file://", "C:", "Users", ".", account))),
            ("file drive 4-slash", "/".join(("file://", "", "C:", "Users", account))),
            ("file loopback drive", "/".join(("file://127.0.0.1", "C:", "Users", account))),
            ("file ipv6 loopback", "/".join(("file://[::1]", "Users", account))),
            # Case-insensitive POSIX Users/home
            ("lower users", "/".join(("", "users", account, "notes.txt"))),
            ("upper USERS", "/".join(("", "USERS", account))),
            ("upper HOME", "/".join(("", "HOME", account, "notes.txt"))),
            ("title Home", "/".join(("", "Home", account))),
            ("lower users runner", "/".join(("", "users", runner, "x.txt"))),
            # Parent-traversal and double-slash POSIX prefixes
            ("runner parent traversal", "/".join(("", "Users", runner, "..", account))),
            ("runner dot parent traversal", "/".join(("", "Users", runner, ".", "..", account))),
            ("runner nested parent traversal", "/".join(("", "Users", runner, "sub", "..", "..", account))),
            ("runner trailing parent", "/".join(("", "Users", runner, ".."))),
            ("runner backslash parent", "/".join(("", "Users", runner)) + bs.join(("", "..", account))),
            ("relative parent Users", "/".join(("..", "Users", account, "notes.txt"))),
            ("double relative parent Users", "/".join(("..", "..", "Users", account, "notes.txt"))),
            ("double relative parent home", "/".join(("..", "..", "home", account, "notes.txt"))),
            ("Windows relative parent Users", bs.join(("..", "..", "Users", account, "notes.txt"))),
            ("double slash Users", "/".join(("", "", "Users", account, "notes.txt"))),
            ("triple slash Users", "/".join(("", "", "", "Users", account))),
            ("double slash home", "/".join(("", "", "home", account, "notes.txt"))),
            ("double slash dot seg", "/".join(("", "", "Users", ".", account))),
            ("double slash runner", "/".join(("", "", "Users", runner))),
            ("dot seg runner", "/".join(("", "Users", ".", runner))),
            # APFS firmlink, Windows extended-length/device, WSL mount, and scoped tilde user paths
            ("APFS absolute Users", "/".join(("", "System", "Volumes", "Data", "Users", account, "notes.txt"))),
            ("APFS bare Users", "/".join(("System", "Volumes", "Data", "Users", account))),
            ("APFS absolute home", "/".join(("", "System", "Volumes", "Data", "home", account))),
            ("APFS dot seg", "/".join(("", "System", "Volumes", "Data", "Users", ".", account))),
            ("APFS file URI", "/".join(("file://", "System", "Volumes", "Data", "Users", account))),
            ("Win extended-length", (bs * 2) + "?" + bs + bs.join(("C:", "Users", account, "notes.txt"))),
            ("Win device namespace", (bs * 2) + "." + bs + bs.join(("C:", "Users", account))),
            ("Win extended forward", "//?/" + "/".join(("C:", "Users", account))),
            ("Win extended JSON", (bs * 4) + "?" + (bs * 2) + (bs * 2).join(("C:", "Users", account))),
            ("Win extended dot seg", (bs * 2) + "?" + bs + bs.join(("C:", "Users", ".", account))),
            ("WSL mount Users", "/".join(("", "mnt", "c", "Users", account, "notes.txt"))),
            ("WSL mount lower dot seg", "/".join(("", "mnt", "d", "users", ".", account))),
            ("WSL double slash", "/".join(("", "", "mnt", "c", "Users", account))),
            ("WSL file URI", "/".join(("file://", "mnt", "c", "Users", account))),
            ("tilde file ext", "~" + account + "/notes.txt"),
            ("tilde dotfile", "~" + account + "/.bashrc"),
            ("tilde subpath", "~" + account + "/work/repo"),
            ("tilde dot seg subpath", "~" + account + "/./work/repo"),
        )
        for label, sample in bypasses:
            with self.subTest(bypass=label):
                self.assertTrue(scan.has_home_path(sample), sample)
                self.assertEqual(scan.shown(sample), "[redacted home-directory path]")
                found = scan.scan_text("notes.txt", sample)
                self.assertEqual(found, [f"home-directory path at notes.txt:1{cure}"])
                self.assertNotIn(account, " ".join(found))

        safe_controls = (
            "/".join(("", "Users", runner)),
            "/".join(("", "Users", runner, "stage-macos.sh")),
            "/".join(("", "Users", runner, ".libration-runner")),
            "HOME=" + "/".join(("", "Users", runner)),
            '"' + "/".join(("", "Users", runner, "a")) + '" ../other',
            "~/Work",
            "~/Work/repo/file.py",
            "~/example.txt",
            "~/",
            "~zero",
            "~1.2",
            "~mask",
            "# (~prompt/4 tokens)",
            "[A-Za-z0-9.+~_/-]+",
            "https://example.edu" + "/".join(("", "home", account)),
            "https://[2001:db8::1]" + "/".join(("", "home", account)),
            "https://" + "/".join(("home", account)),
            "http://" + "/".join(("users", account)),
            "https://example.edu/~" + account + "/notes.txt",
            "/".join(("", "Users", "")),
            "/".join(("", "Users", ".", "")),
            "/".join(("", "home", "..", "etc")),
            bs.join(("C:", "Users", ".", "")),
            bs.join(("C:", "Users", "..", "Windows")),
            (bs * 2) + "?" + bs + bs.join(("C:", "Windows", "System32")),
            "/".join(("", "mnt", "c", "Users", "")),
            "/".join(("", "mnt", "c", "Users", "..", "Windows")),
            "/System/Volumes/Data",
            "/".join(("..", "Users", "")),
            "/".join(("..", "..", "home", "..", "etc")),
            "/".join((".", "Users", account, "notes.txt")),
            "/".join(("docs", "Users", account, "notes.txt")),
        )
        for sample in safe_controls:
            with self.subTest(safe=sample):
                self.assertFalse(scan.has_home_path(sample), sample)
                self.assertEqual(scan.scan_text("notes.txt", sample), [])

    def test_home_path_scan_stays_linear_on_200k_adversarial_inputs(self):
        import time
        runner = "/".join(("", "Users", "libration-ci"))
        bs = chr(92)
        payloads = (
            ("slashes", "/" * 200_000),
            ("users dot slashes", "/".join(("", "Users", "")) + "./" * 100_000),
            ("users dots", "/".join(("", "Users", "")) + "." * 200_000),
            ("windows dot backslashes", bs.join(("C:", "Users", "")) + ("." + bs) * 100_000),
            ("backslashes", bs * 200_000),
            ("parent traversal", "../" * 66_666),
            ("delimited parent traversal", "!../" * 50_000),
            ("repeated runner tokens", ("!" + runner + "/!") * 9_100),
            ("long runner subpath", runner + "/" + "a/" * 100_000),
            ("open double slash", "//" + "a" * 200_000),
            ("open ipv6 bracket", "//[" + "a" * 200_000),
            ("repeated tilde", "!~a/" * 50_000),
            ("long tilde user", "~" + "a" * 200_000 + "/b"),
            ("long tilde segment", "~" + "fictional/" + "a" * 200_000),
            ("apfs dot slashes", "/System/" + "./" * 100_000),
            ("file uri slashes", "file://" + "/" * 200_000),
        )
        for label, payload in payloads:
            with self.subTest(payload=label):
                t0 = time.perf_counter()
                matched = scan.has_home_path(payload)
                elapsed = time.perf_counter() - t0
                self.assertFalse(matched)
                self.assertLess(elapsed, 1.0, f"{label} took {elapsed:.4f}s")

    def test_pre_screen_p1_bracketed_ipv6_quoted_runner_and_ci_workspace_shown(self):
        """#1072 pre-screen P1 cures: expanded IPv6 file URIs and bracketed comments cannot bypass PATH_START,
        quoted or punctuated runner parent traversals cannot bypass RUNNER_SUBPATH, and shown() masks
        non-traversing Ubuntu CI workspace tracebacks while scan_text still rejects them."""
        runner = "/".join(("", "Users", "libration-ci"))
        account = "fictional-user"
        must_reject = (
            "file://[0:0:0:0:0:0:0:1]" + "/".join(("", "Users", account, "notes.txt")),
            "file://[::ffff:127.0.0.1]" + "/".join(("", "Users", account, "notes.txt")),
            "//[todo]" + "/".join(("", "Users", account, "secret.txt")),
            f'"{runner}/my folder/../{account}/notes.txt"',
            f"{runner}/a,b/../{account}",
            f"{runner}/dir(1)/../{account}",
            f'"{runner}"/../{account}',
        )
        for sample in must_reject:
            with self.subTest(reject=sample):
                self.assertTrue(scan.has_home_path(sample), sample)
                self.assertNotEqual(scan.scan_text("notes.txt", sample), [])
                self.assertEqual(scan.shown(sample), "[redacted home-directory path]")
        safe_quoted = f'"{runner}/a" ../other'
        self.assertFalse(scan.has_home_path(safe_quoted))
        self.assertEqual(scan.scan_text("notes.txt", safe_quoted), [])
        # CI workspace path: scan_text still rejects committed Ubuntu CI workspace paths, while shown() keeps tracebacks readable.
        ci_root = "/".join(("", "home", "runner", "work", ""))
        ci_frame = f'File "{ci_root}platform/platform/packages/spine/x.py", line 42'
        self.assertTrue(scan.has_home_path(ci_frame))
        self.assertNotEqual(scan.scan_text("notes.txt", ci_frame), [])
        self.assertEqual(scan.shown(ci_frame, ""), 'File "[ci-workspace]/platform/platform/packages/spine/x.py", line 42')
        self.assertEqual(scan.shown("/".join(("", "home", "runner", ".ssh", "id"))), "[redacted home-directory path]")
        self.assertEqual(scan.shown(f"{ci_root}platform/../../{account}/secret"), "[redacted home-directory path]")
        self.assertEqual(scan.shown(f'{ci_frame} and ' + "/".join(("", "Users", account, "x"))), "[redacted home-directory path]")

    def test_round4_shell_token_boundaries_spoofing_and_linear_scaling(self):
        """#1072 Round-4 edge cases: anti-spoofed [ci-workspace]/ check, nested/escaped/unclosed quotes,
        file:// host/port/userinfo authorities, dot-prefixed parent traversals, and O(N) scaling."""
        import time
        runner = "/".join(("", "Users", "libration-ci"))
        ci_root = "/".join(("", "home", "runner", "work", ""))
        account = "fictional-user-r4"
        bs = chr(92)
        home_seg = "/".join(("", "home", account, "x.py"))
        users_seg = "/".join(("", "Users", account, "x.py"))

        # Spoofed literal [ci-workspace]/home/... must still redact (even alongside a real CI workspace path).
        for spoof in (
            "[ci-workspace]" + home_seg,
            "[ci-workspace]" + users_seg,
            f'File "{ci_root}repo/a.py" and [ci-workspace]' + home_seg,
        ):
            with self.subTest(spoof=spoof):
                self.assertEqual(scan.shown(spoof, ""), "[redacted home-directory path]")

        # Genuine CI workspace checkouts starting with home/ or users/ remain readable.
        for folder in ("home", "users", "Users"):
            frame = f'File "{ci_root}{folder}/app/test.py", line 1'
            self.assertEqual(scan.shown(frame, ""), f'File "[ci-workspace]/{folder}/app/test.py", line 1')

        # Non-file IPv6 bracketed URLs and safe quoted CI workspace controls stay intact.
        ipv6_url = "https://[2001:db8::1]" + ci_root + "guide"
        self.assertEqual(scan.shown(ipv6_url, ""), ipv6_url)
        self.assertEqual(scan.shown(f'cp "{ci_root}a" ../other', ""), 'cp "[ci-workspace]/a" ../other')

        # Non-canonical CI workspace prefixes and cross-quote / immediate-dotdot CI traversals stay redacted.
        for bad_ci in (
            "file://workstation.local" + ci_root + "repo/x.py",
            "file://" + ci_root * 3,
            "/".join((".", "..")) + ci_root + "repo/x.py",
            ci_root + "..",
            f'"{ci_root}.."',
            f'"{ci_root}a \'{ci_root}b" /../../{account}/secret\'',
            f"'{ci_root}a \"{ci_root}b' /../../{account}/secret\"",
        ):
            with self.subTest(bad_ci=bad_ci):
                self.assertEqual(scan.shown(bad_ci, ""), "[redacted home-directory path]")

        # Additional shell-escaping, split-quote dotdot, JSON-escaped quote, unclosed quote, and file:// edge cases.
        must_reject = (
            f"{runner}/a/'.'./{account}",
            f'{runner}/a/".""."/{account}',
            f"{runner}/a/.{bs}./{account}",
            f'"{runner}/a{bs}" /../{account}/secret"',
            f'{runner}/a{bs}{bs}" /../{account}"',
            f'"{runner}/a{bs}{bs}""/../{account}"',
            f'({runner}/..)',
            f'"{runner}/my folder/../{account}',
            f'{{"cmd": "cat {bs}"{runner}/my folder/../{account}{bs}""}}',
            "file://user@workstation.example.edu:8080" + users_seg,
            "file://workstation.local" + "/".join(("", "C:", "Users", account, "x.txt")),
            "file://" + "/".join(("C|", "Users", account, "x.txt")),
            "/".join((".", ".", "..", "Users", account, "x.txt")),
            "/".join((".", "..", ".", "home", account, "x.txt")),
        )
        for sample in must_reject:
            with self.subTest(reject=sample):
                self.assertTrue(scan.has_home_path(sample), sample)
                self.assertEqual(scan.shown(sample), "[redacted home-directory path]")

        # Safe controls (unclosed/trailing-backslash/JSON-escaped/split-filename without `..`).
        must_allow = (
            f'"{runner}/a',
            f"{runner}/a{bs}",
            f"{runner}/foo..bar",
            f"{runner}/.../{account}",
            f"{runner}/..hidden/{account}",
            f'{{"cmd": "cp {bs}"{runner}/a{bs}" ../other"}}',
            "/".join((".", ".", "Users", account, "x.txt")),
            bs.join((".", "Users", account, "x.txt")),
        )
        for sample in must_allow:
            with self.subTest(allow=sample):
                self.assertFalse(scan.has_home_path(sample), sample)

        # Strictly linear O(N) timing on 180k-char CI_WORK and unclosed-quote payloads.
        stress = (
            ("shown_ci_work_180k", lambda s: scan.shown(s, ""), ci_root * 10_000),
            ("shown_unclosed_quote_180k", lambda s: scan.shown(s, ""), '"' + (ci_root + " ") * 9_470),
            ("has_home_unclosed_quote_180k", scan.has_home_path, '"' + (runner + "/a ") * 8_180),
        )
        for label, fn, payload in stress:
            with self.subTest(stress=label):
                t0 = time.perf_counter()
                fn(payload)
                elapsed = time.perf_counter() - t0
                self.assertLess(elapsed, 1.5, f"{label} took {elapsed:.4f}s")

    def test_round7_pre_screen_p0_and_p1_cures(self):
        """#1072 Round-7 pre-screen cures (P0-1..P0-6, P1-1): O(N) trailing-dot plain-tail memoization,
        percent/entity/hex escaped dots, strict backtick & post-comma allowlists, triple-quote/JSON
        hardening, dual-ANSI & expanded ESC/C1/caret/OSC stripping, non-file URL + file: URI + _USER
        shell forms, and widened JSON whitespace lookbehinds + Windows Volume GUID paths."""
        import time
        runner = "/".join(("", "Users", "libration-ci"))
        ci_root = "/".join(("", "home", "runner", "work", ""))
        account = "fictional-user-r7"
        bs = chr(92)
        users_path = "/".join(("", "Users", account, "secret.txt"))
        home_path = "/".join(("", "home", account, "secret.txt"))

        # P0-1 & P0-A: trailing "/. " and repeated escaped-OSC payloads stay strictly O(N).
        for label, fn, payload in (
            ("runner_trailing_dot_1600", scan.has_home_path, (runner + "/-") * 1_600 + "/. "),
            ("ci_trailing_dot_1600", lambda s: scan.shown(s, ""), (ci_root + "-") * 1_600 + "/. "),
            ("esc_osc_x1b_8k", scan.has_home_path, (bs + "x1b]") * 8_000),
            ("esc_osc_u001b_8k", scan.has_home_path, (bs + "u001b]") * 8_000),
            ("esc_osc_e_8k", scan.has_home_path, (bs + "e]") * 8_000),
            ("esc_osc_033_8k", scan.has_home_path, (bs + "033]") * 8_000),
            ("esc_osc_bs_20k", scan.has_home_path, (bs + "x1b]") + (bs * 2) * 20_000),
        ):
            with self.subTest(perf=label):
                t0 = time.perf_counter()
                fn(payload)
                elapsed = time.perf_counter() - t0
                self.assertLess(elapsed, 1.5, f"{label} took {elapsed:.4f}s")

        must_reject = (
            # P0-2: percent / double-percent / entity / braced-hex escaped dots
            ("pct dotdot runner", f"{runner}/%2e%2e/{account}/secret"),
            ("double pct dotdot runner", f"{runner}/%252e%252e/{account}/secret"),
            ("html entity dotdot runner", f"{runner}/&#46;&#46;/{account}/secret"),
            ("hex entity dotdot runner", f"{runner}/&#x2e;&#x2e;/{account}/secret"),
            ("braced hex dotdot runner", f"{runner}/{bs}x{{2e}}{bs}x{{2e}}/{account}/secret"),
            # P0-3: backtick inside squotes, unbalanced backtick, or post-backtick ')'
            ("squote wrapped backtick runner", f"'x `{runner}/a` /../{account}/secret'"),
            ("unbalanced backtick runner", f"`cmd {runner}/a` /../{account}/secret"),
            ("post-backtick rparen runner", f"(`{runner}/a`) /../{account}/secret"),
            # P0-4: post-comma quote, triple-squote backslash/4-quote, quad-dquote bash inversion, fake JSON
            ("post-comma quote runner", f'"{runner}/a","/../{account}/secret"'),
            ("triple squote bs runner", f"'''a{bs}''' '{runner}/a' '/../{account}/secret'"),
            ("triple squote 4q runner", f"'''a'''' '{runner}/a' '/../{account}/secret'"),
            ("quad dquote inversion runner", f'"""a"""" "{runner}/a" "/../{account}/secret"'),
            ("shell spoofed json obj", f'{{ :; }}; echo : "cp {bs}"{runner}/a{bs}" /../{account}/secret"'),
            # P0-5: dual-ANSI, caret CSI, 2-byte ESC, double-escaped OSC, escaped C1 CSI
            ("dual ansi split Users", f"foo\x1b[31m/U\x1b[0msers/{account}/secret"),
            ("dual ansi mid Users", f"x\x1b[31m/Users/\x1b[0m{account}/secret"),
            ("caret ansi CSI Users", f"foo^[[31m{users_path}^[[0m"),
            ("2-byte ESC charset Users", f"foo\x1b(B{users_path}"),
            ("escaped OSC BEL Users", f"foo{bs}x1b]0;title{bs}x07{users_path}"),
            ("double escaped C1 CSI Users", f"foo{bs}{bs}u009b31m{users_path}"),
            # P0-6: non-file URL + file: URI forms, file:\\ UNC/WSL, and _USER shell forms
            ("https path file host Users", f"https://example.edu/file://host{users_path}"),
            ("https path api-file single Users", f"https://example.edu/api-file:{users_path}"),
            ("file backslash UNC Users", "file:" + (bs * 2) + bs.join(("server", "Users", account, "x"))),
            ("file ext UNC Users", "file:" + (bs * 2) + "?" + bs + bs.join(("UNC", "srv", "Users", account, "x"))),
            ("file backslash WSL home", "file:" + (bs * 2) + bs.join(("wsl$", "Ubuntu", "home", account, "x"))),
            ("user dot-bs", "/".join(("", "Users", "." + bs + account, "x"))),
            ("user bs-dot", "/".join(("", "Users", bs + "." + account, "x"))),
            ("user quotes-bs", "/".join(("", "Users", '""' + bs + account, "x"))),
            ("user dot-quoted", "/".join(("", "Users", '."a"lice', "x"))),
            ("user ansi-c hex", "/".join(("", "Users", "$'" + bs + "x61'lice", "x"))),
            ("user ansi-c oct", "/".join(("", "Users", "$'" + bs + "141'lice", "x"))),
            ("user dot-brace", "/".join(("", "Users", ".{a," + account + "}", "x"))),
            # P1-1: \v, \x20, \u0020 lookbehinds + Windows NT Volume GUID
            ("escaped \\v Users", f"msg{bs}v{users_path}"),
            ("escaped \\x20 Users", f"msg{bs}x20{users_path}"),
            ("escaped \\u0020 home", f"msg{bs}u0020{home_path}"),
            ("Win Volume GUID Users",
             (bs * 2) + "?" + bs + bs.join(("Volume{01234567-89ab-cdef-0123-456789abcdef}", "Users", account, "x"))),
            # P0-B: bracket globs and command-substitution dots on runner
            ("glob dot-bracket runner", f"{runner}/.[.]/{account}/secret"),
            ("glob double-bracket runner", f"{runner}/[.][.]/{account}/secret"),
            ("glob bracket-dot runner", f"{runner}/[.]./{account}/secret"),
            ("cmdsub dollar echo dot runner", f"{runner}/$( echo . )$( echo . )/{account}/secret"),
            ("cmdsub backtick echo dot runner", f"{runner}/` echo . `` echo . `/{account}/secret"),
            ("cmdsub dollar printf dot runner", f"{runner}/$( printf . )$( printf . )/{account}/secret"),
            # P0-C: offset-based clean_spaced dual-ANSI, C1 ST OSC, and escaped 2-byte ESC 7
            ("ansi clean_spaced Users", f"foo\x1b[31m/Users\x1b[0m/{account}"),
            ("ansi clean_spaced home", f"x\x1b[31m/home\x1b[0m/{account}/secret"),
            ("escaped ansi clean_spaced Users", f"foo{bs}x1b[31m/Users{bs}x1b[0m/{account}"),
            ("escaped ansi clean_spaced Win drive", f"foo{bs}x1b[31mC{bs}x1b[0m:{bs}Users{bs}{account}"),
            ("ansi clean_spaced tilde", f"foo\x1b[31m~{account}\x1b[0m/a/b"),
            ("ansi clean_spaced file URI", f"foo\x1b[31mfile\x1b[0m://host{users_path}"),
            ("ansi clean_spaced dotdot Users", f"foo\x1b[31m.\x1b[0m./Users/{account}"),
            ("escaped OSC C1 ST Users", f"{bs}x1b]0;title{bs}x9c{users_path}"),
            ("escaped 2-byte ESC 7 Users", f"{bs}x1b7{users_path}"),
        )
        for label, sample in must_reject:
            with self.subTest(reject=label):
                self.assertTrue(scan.has_home_path(sample), sample)
                self.assertEqual(scan.shown(sample), "[redacted home-directory path]", sample)

        # P0-B: command-substitution dots on CI_WORK must also redact in shown().
        for label, ci_sample in (
            ("ci cmdsub dollar echo dot", f"{ci_root}$( echo . )$( echo . )/.ssh/id_rsa"),
            ("ci cmdsub backtick echo dot", f"{ci_root}` echo . `` echo . `/.ssh/id_rsa"),
            ("ci cmdsub dollar printf dot", f"{ci_root}$( printf . )$( printf . )/.ssh/id_rsa"),
        ):
            with self.subTest(ci_reject=label):
                self.assertEqual(scan.shown(ci_sample, ""), "[redacted home-directory path]", ci_sample)

        # Safe controls remain accepted.
        for safe in (
            f's = """hello""""; p = "{runner}/a"  # ../other',
            bs.join(("C:", "Users", "..", "Windows")),
            "/".join(("", "Users", ".", "")),
            f"{runner}/a%20b",
            f"(`{runner}`, note `.github/workflows/x.yml`)",
            json.dumps({"cmd": f'cp "{runner}/a" ../other'}),
        ):
            with self.subTest(safe=safe):
                self.assertFalse(scan.has_home_path(safe), safe)

    def test_round8_p0_cures(self):
        """#1072 Round-8 cures beyond the R7 witness: C1 DCS/SOS/PM/APC & ESC PM/SOS stripping,
        escaped C1 OSC & ESC DCS/APC, zero-dot shell globs/vars, multiline `#` single-quote
        comments, JSON decoded-value scanning & Unicode escapes, `file:` JSON whitespace lookbehind,
        multi-level/quoted tilde traversals, and strictly linear O(N) timing."""
        import json
        import time
        runner = "/".join(("", "Users", "libration-ci"))
        ci_root = "/".join(("", "home", "runner", "work", ""))
        account = "fictional-user-r8"
        bs = chr(92)
        users_path = "/".join(("", "Users", account, "secret.txt"))
        home_path = "/".join(("", "home", account, "secret.txt"))

        must_reject = (
            # C1 DCS / SOS / PM / APC and raw ESC PM / SOS splitting paths
            ("raw C1 DCS split Users", "/U\x901$r\x9c" + "/".join(("sers", account, "secret"))),
            ("raw C1 SOS split Users", "/U\x98sos\x9c" + "/".join(("sers", account, "secret"))),
            ("raw C1 PM split Users", "/U\x9epm\x9c" + "/".join(("sers", account, "secret"))),
            ("raw C1 APC split Users", "/U\x9fGi=1\x9c" + "/".join(("sers", account, "secret"))),
            ("raw ESC PM split Users", f"/U\x1b^pm\x1b{bs}" + "/".join(("sers", account, "secret"))),
            ("raw ESC SOS split Users", f"/U\x1bXsos\x1b{bs}" + "/".join(("sers", account, "secret"))),
            ("escaped C1 OSC split Users", f"/U{bs}x9d0;t{bs}x9c" + "/".join(("sers", account, "secret"))),
            ("escaped ESC DCS split Users", f"/U{bs}eP1$r{bs}e{bs}{bs}" + "/".join(("sers", account, "secret"))),
            ("escaped ESC APC split Users", f"/U{bs}x1b_Gi=1{bs}x1b{bs}{bs}" + "/".join(("sers", account, "secret"))),
            # Zero-dot globs/vars and overlong/triple-percent dot escapes on runner
            ("zero-dot qmark glob runner", f"{runner}/??/{account}/secret"),
            ("zero-dot star glob runner", f"{runner}/*/{account}/secret"),
            ("zero-dot bracket glob runner", f"{runner}/[[:punct:]][[:punct:]]/{account}/secret"),
            ("zero-dot var runner", f"{runner}/$DOTDOT/{account}/secret"),
            ("quoted var runner", f'{runner}/a/"$DOTDOT"/{account}/secret'),
            ("brace glob runner", f"{runner}/a/{{??,x}}/{account}/secret"),
            ("triple-pct dotdot runner", f"{runner}/%25252e%25252e/{account}/secret"),
            ("overlong utf8 dot runner", f"{runner}/%c0%ae%c0%ae/{account}/secret"),
            # JSON decoded-value scanning, \u2029, \^@, file: JSON ws lookbehind
            ("JSON unicode-escaped Users", f'{{"p": "{bs}u002fUsers{bs}u002f{account}{bs}u002fsecret"}}'),
            ("JSON \\u2029 PSEP Users", json.dumps({"log": f"err\u2029{users_path}"})),
            ("escaped \\^@ NUL Users", f"err{bs}^@{users_path}"),
            ("escaped \\u00a0 file URI", f"err{bs}u00a0file://{users_path}"),
            # Tilde multi-level / quoted / escaped traversals
            ("tilde single-quoted dotdot", "/".join(("~", "'..'", account, "secret"))),
            ("tilde bs-prefix dotdot", "/".join(("~", bs + "..", account, "secret"))),
            ("tilde quoted subdir 2-dotdot", "/".join(("~", '"sub"', "..", "..", account, "secret"))),
            ("tilde 3-level dotdot", "/".join(("~", "a", "b", "..", "..", "..", account, "secret"))),
            # Multiline # single-quote comment desync
            ("multiline comment unclosed sq", f"# comment 'unclosed\ncat '--dir={runner}/my dir/../{account}/secret'"),
            # R8 pre-screen P0-1: _ScanCtx parity inside "$(...)" / /* " */ / `"` / "a\"
            ("dquote cmdsub nested dquote", f'echo "$(dd "if={runner}/my dir/../../{account}/secret")"'),
            ("c block comment dquote", f'/* " */ const p = " {runner}/my dir/../../{account}/secret";'),
            ("js template backtick dquote", f'const x = `"`; const p = ":{runner}/my dir/../../{account}/secret";'),
            ("non-json escaped dquote parity", f'echo "a{bs}" " {runner}/my dir/../../{account}/secret"'),
            ("cpp line comment dquote", f'// comment "unclosed\nconst p = " {runner}/my dir/../../{account}/secret";'),
            # R8 pre-screen P0-2: bash extglob & zero-dot backtick pipelines / single-quoted backticks
            ("extglob dot-at runner", f"{runner}/.@(.)/{account}/secret"),
            ("extglob dot-plus runner", f"{runner}/.+(.)/{account}/secret"),
            ("extglob dot-bang runner", f"{runner}/.!(a)/{account}/secret"),
            ("extglob double-bang runner", f"{runner}/!(a)!(a)/{account}/secret"),
            ("extglob quoted-bang runner", f'{runner}/a/""!(a)!(a)/{account}/secret'),
            ("zero-dot backtick pipeline", f"cat `echo {runner}/XX/{account}/secret | awk '{{print}}'`"),
            ("squote zero-dot backtick runner", f"cat 'x `{runner}/a` `printf %c%c 46 46` /{account}'"),
            # R8 pre-screen P0-3: _TILDE_USER quoted/escaped segments and brace expansion
            ("tilde single-quoted split dot", "/".join(("~", "'.''.'", account, "secret"))),
            ("tilde double-quoted split dot", "/".join(("~", '".""."', account, "secret"))),
            ("tilde seg trailing dquotes", "/".join(("~", 'a""', "..", "..", account, "secret"))),
            ("tilde seg trailing squotes", "/".join(("~", "a''", "..", "..", account, "secret"))),
            ("tilde seg escaped space", "/".join(("~", f"a{bs} b", "..", "..", account, "secret"))),
            ("tilde seg escaped char", "/".join(("~", f"a{bs}b", "..", "..", account, "secret"))),
            ("tilde brace traversal", "/".join(("~", f"{{a,../{account}/secret}}"))),
            ("tilde sub brace traversal", "/".join(("~", "sub", f"{{a,../../{account}/secret}}"))),
            # R8 pre-screen P0-4: log-prefixed / trailing-; / JSONL / 20k-deep JSON with \u002f
            ("log-prefixed JSON \\u002f", f'INFO: {{"p": "{bs}u002fUsers{bs}u002f{account}{bs}u002fsecret"}}'),
            ("trailing-semi JSON \\u002f", f'{{"p": "{bs}u002fUsers{bs}u002f{account}{bs}u002fsecret"}};'),
            ("JSONL multi-obj \\u002f", f'{{"a": 1}}\n{{"p": "{bs}u002fUsers{bs}u002f{account}{bs}u002fsecret"}}'),
            ("20k-deep JSON \\u002f", "[" * 20_000 + f'"{bs}u002fUsers{bs}u002f{account}{bs}u002fsecret"' + "]" * 20_000),
            # R8 pre-screen P1-1: _NON_FILE_URL Markdown underscore & tilde adjacency
            ("md single underscore URL", f"_https://example.edu_{users_path}"),
            ("md double underscore URL", f"__https://example.edu__{users_path}"),
            ("md path trailing underscore URL", f"https://example.edu/api_{users_path}"),
            ("url tilde adjacency", f"https://example.edu~{account}/notes.txt"),
            # R8 pre-screen P1-2: lone C1 controls, escaped 2-byte ESC, HTML5/overlong/Perl dots, %7c & wsl%2e
            ("lone C1 SS2 split Users", "/U\x8esers/" + "/".join((account, "secret"))),
            ("lone C1 SS3 split Users", "/U\x8fsers/" + "/".join((account, "secret"))),
            ("lone C1 ST split Users", "/U\x9csers/" + "/".join((account, "secret"))),
            ("escaped ESC G1 charset Users", f"/U{bs}x1b)B" + "/".join(("sers", account, "secret"))),
            ("escaped ESC RI Users", f"/U{bs}x1bM" + "/".join(("sers", account, "secret"))),
            ("caret ESC charset Users", f"/U^[(B" + "/".join(("sers", account, "secret"))),
            ("caret ESC OSC BEL Users", f"/U^[]0;t^G" + "/".join(("sers", account, "secret"))),
            ("html5 no-semi dec dot runner", f"{runner}/&#46&#46/{account}/secret"),
            ("html5 no-semi hex dot runner", f"{runner}/&#x2e&#x2e/{account}/secret"),
            ("overlong 3-byte utf8 dot runner", f"{runner}/%e0%80%ae%e0%80%ae/{account}/secret"),
            ("double-pct overlong dot runner", f"{runner}/%25c0%25ae%25c0%25ae/{account}/secret"),
            ("perl octal braced dot runner", f"{runner}/{bs}o{{56}}{bs}o{{56}}/{account}/secret"),
            ("file URI %7c pipe drive Users", "file:///C%7C/" + "/".join(("Users", account, "secret"))),
            ("file URI wsl%2elocalhost home", "file://wsl%2elocalhost/" + "/".join(("Ubuntu", "home", account, "secret"))),
        )
        for label, sample in must_reject:
            with self.subTest(reject=label):
                self.assertTrue(scan.has_home_path(sample), sample)
                self.assertEqual(scan.shown(sample), "[redacted home-directory path]", sample)

        # CI workspace C1 DCS/PM/APC/SOS and zero-dot glob/var traversals must redact in shown().
        for label, ci_sample in (
            ("CI C1 DCS dotdot", f"{ci_root}.\x90dcs\x9c./.\x90dcs\x9c./{account}/secret"),
            ("CI C1 PM dotdot", f"{ci_root}\x9epm\x9c..\x9epm\x9c/{account}/secret"),
            ("CI C1 APC dotdot", f"{ci_root}\x9fapc\x9c..\x9fapc\x9c/{account}/secret"),
            ("CI C1 SOS dotdot", f"{ci_root}\x98sos\x9c..\x98sos\x9c/{account}/secret"),
            ("CI zero-dot qmark", f"{ci_root}??/{account}/secret"),
            ("CI zero-dot var", f"{ci_root}$DOTDOT/{account}/secret"),
            ("CI multiline comment sq", f"# comment 'unclosed\ncat '--dir={ci_root}my dir/../../{account}/secret'"),
            ("CI dquote cmdsub nested dquote", f'echo "$(dd "if={ci_root}my dir/../../../{account}/secret")"'),
            ("CI extglob dot-at", f"{ci_root}.@(.)/.@(.)/{account}/secret"),
            ("CI extglob double-bang", f"{ci_root}!(a)!(a)/{account}/secret"),
            ("CI zero-dot backtick pipeline", f"cat `echo {ci_root}XX/{account}/secret | awk '{{print}}'`"),
            ("CI squote zero-dot backtick", f"cat 'x `{ci_root}a` `printf %c%c 46 46` /{account}'"),
        ):
            with self.subTest(ci_reject=label):
                self.assertEqual(scan.shown(ci_sample, ""), "[redacted home-directory path]", ci_sample)

        # Safe controls remain accepted; multiline `#` comment is fail-closed in has_home_path
        # while line-by-line scan_text still accepts it.
        comment_script = f'# clean comment\ncp "{runner}/a" ../other'
        self.assertEqual(scan.scan_text("script.sh", comment_script), [])
        self.assertTrue(scan.has_home_path(comment_script))
        for safe in (
            f'exec /usr/bin/env -i PATH=/usr/bin:/bin HOME={runner} LC_ALL=C "$BRIDGE" "$@"',
            "https://example.edu/~" + account + "/notes.txt",
            "https://example.edu/my_dir" + home_path,
            "https://[2001:db8::1]" + home_path,
            "~/Work/repo/file.py",
        ):
            with self.subTest(safe=safe):
                self.assertFalse(scan.has_home_path(safe), safe)

        # Strictly linear O(N) timings for Round-8 patterns (100k chars < 1.5s with hosted-CI margin).
        for label, fn, payload in (
            ("raw_c1_osc_100k", scan.has_home_path, "\x9d" * 100_000),
            ("raw_c1_dcs_100k", scan.has_home_path, "\x90" * 100_000),
            ("raw_esc_dcs_100k", scan.has_home_path, "\x1bP" * 50_000),
            ("esc_c1_osc_100k", scan.has_home_path, (bs + "x9d") * 25_000),
            ("caret_osc_100k", scan.has_home_path, "^[]" * 33_000),
            ("tilde_repeat_100k", scan.has_home_path, "~/a/" * 25_000),
            ("tilde_brace_100k", scan.has_home_path, "~/" + "{" * 50_000),
            ("nested_json_100k", scan.has_home_path, "[" * 50_000 + "]" * 50_000),
            ("deep_json_esc_100k", scan.has_home_path, "[" * 45_000 + f'"{bs}u0061"' + "]" * 45_000),
            ("url_underscores_100k", scan.has_home_path, "https://example.edu/" + "_" * 100_000),
        ):
            with self.subTest(perf=label):
                t0 = time.perf_counter()
                fn(payload)
                elapsed = time.perf_counter() - t0
                self.assertLess(elapsed, 1.5, f"{label} took {elapsed:.4f}s")

    def test_round9_pre_screen_p0_and_p1_cures(self):
        """#1072 Round-9 pre-screen cures (P0-1..P0-4, P1-1): JS escaped-backtick templates &
        keyword-prefixed regex literals, generalized O(N) shell quote/backslash/brace segment
        unwrapping, 1-2 digit Python octal escapes, unified ANSI+invisible-control prefix+split
        stripping (including Cf soft hyphen/CGJ/ALM/MVS/VS), and tilde ANSI-C/empty-quote braces."""
        import time
        runner = "/".join(("", "Users", "libration-ci"))
        ci_root = "/".join(("", "home", "runner", "work", ""))
        account = "fictional-user-r9"
        u_dir = "Us" + "ers"
        h_dir = "ho" + "me"
        bs = chr(92)
        users_path = "/".join(("", u_dir, account, "secret.txt"))

        must_reject = (
            # P0-1: JS template escaped backtick & JS regex after keyword
            ("JS template escaped backtick squote",
             f"const s = `a{bs}`b'`; const p = ' {runner}/my dir/../../{account}/secret';"),
            ("JS return regex quote parity",
             f'function f(){{return/"/;}}; const p = " {runner}/my dir/../../{account}/secret";'),
            ("JS typeof regex squote parity",
             f"const x = typeof/'/; const p = ' {runner}/my dir/../../{account}/secret';"),
            # P0-2: generalized inline/empty/$-quotes, bs-split roots, partial/nested/quoted braces
            ("adjacent dquotes Users", "/".join(("", '"U""sers"', account, "secret"))),
            ("mixed quote runs Users", "/".join(("", 'U"s"\'e\'"r"s', account, "secret"))),
            ("leading empty dquotes Users", "/".join(("", '""' + u_dir, account, "secret"))),
            ("trailing empty dquotes Users", "/".join(("", u_dir + '""', account, "secret"))),
            ("ANSI-C mid-quote Users", "/".join(("", "U$'s'ers", account, "secret"))),
            ("locale dquote Users", "/".join(("", '$"' + u_dir + '"', account, "secret"))),
            ("Windows adjacent dquotes Users", bs.join(("C:", '"U""sers"', account, "secret"))),
            ("APFS bs-escaped System", "/".join(("", f"S{bs}ystem", "Volumes", "Data", u_dir, account, "secret"))),
            ("JSON double-bs Users", "/".join(("", f"{bs}{bs}U{bs}{bs}s{bs}{bs}e{bs}{bs}r{bs}{bs}s", account, "secret"))),
            ("brace partial mid Users", "/".join(("", "U{s,x}ers", account, "secret"))),
            ("brace partial head Users", "/".join(("", "{U,u}sers", account, "secret"))),
            ("brace partial tail Users", "/".join(("", "User{s,z}", account, "secret"))),
            ("brace partial mid home", "/".join(("", "h{o,a}me", account, "secret"))),
            ("brace 1-level nested Users", "/".join(("", "{{" + u_dir + ",a},b}", account, "secret"))),
            ("brace quoted branch Users", "/".join(("", '{"' + u_dir + '",tmp}', account, "secret"))),
            # P0-3: Python 1-2 digit octal escapes (\57, \40, \12, \11, \15)
            ("Python 2-digit octal \\57 Users", f'p = "{bs}57{u_dir}{bs}57{account}{bs}57secret"'),
            ("Python 2-digit octal \\40 Users", f'p = "err{bs}40{users_path}"'),
            ("Python 2-digit octal \\12 Users", f'p = "err{bs}12{users_path}"'),
            ("Python 2-digit octal \\11 Users", f'p = "err{bs}11{users_path}"'),
            ("Python 2-digit octal \\15 Users", f'p = "err{bs}15{users_path}"'),
            # P0-4: unified ANSI + invisible-control prefix + split + Cf chars
            ("ZWSP prefix + ZWSP split Users", f"foo\u200b/U\u200bsers/{account}/secret"),
            ("NUL prefix + NUL split Users", f"foo\x00/U\x00sers/{account}/secret"),
            ("C1 SS2 prefix + SS2 split Users", f"foo\x8e/U\x8esers/{account}/secret"),
            ("soft hyphen split Users", f"/U\u00adsers/{account}/secret"),
            ("CGJ split Users", f"/U\u034fsers/{account}/secret"),
            ("ALM split Users", f"/U\u061csers/{account}/secret"),
            ("VS1 split Users", f"/U\ufe00sers/{account}/secret"),
            ("soft hyphen runner dotdot", f"{runner}/.\u00ad./{account}/secret"),
            # P1-1: tilde ANSI-C dotdot & empty-quote brace
            ("tilde ANSI-C dotdot", "/".join(("~", "$'..'", account, "secret"))),
            ("tilde ANSI-C hex dotdot", "/".join(("~", f"$'{bs}x2e{bs}x2e'", account, "secret"))),
            ("tilde ANSI-C oct dotdot", "/".join(("~", f"$'{bs}56{bs}56'", account, "secret"))),
            ("tilde empty-dquote brace", "/".join(("~", f'""{{a,../{account}/secret}}'))),
            ("tilde empty-squote brace", "/".join(("~", f"''{{a,../{account}/secret}}"))),
        )
        for label, sample in must_reject:
            with self.subTest(reject=label):
                self.assertTrue(scan.has_home_path(sample), sample)
                self.assertEqual(scan.shown(sample), "[redacted home-directory path]", sample)

        # CI workspace equivalents must redact in shown().
        for label, ci_sample in (
            ("CI JS template escaped backtick",
             f"const s = `a{bs}`b'`; const p = ' {ci_root}my dir/../../{account}/secret';"),
            ("CI JS return regex",
             f'function f(){{return/"/;}}; const p = " {ci_root}my dir/../../{account}/secret";'),
            ("CI JS typeof regex",
             f"const x = typeof/'/; const p = ' {ci_root}my dir/../../{account}/secret';"),
            ("CI soft hyphen dotdot",
             f"{ci_root}.\u00ad./.\u00ad./{account}/secret"),
        ):
            with self.subTest(ci_reject=label):
                self.assertEqual(scan.shown(ci_sample, ""), "[redacted home-directory path]", ci_sample)

        # Safe controls remain accepted.
        for safe in (
            f'cp "{runner}/a" ../other',
            f's = """hello""""; p = "{runner}/a"  # ../other',
            f"{runner}/stage-macos.sh",
            "/".join(("docs", u_dir, account, "notes.txt")),
            "/".join((".", u_dir, account, "notes.txt")),
            "/".join(("~", "Work", "repo", "file.py")),
            f'r"\\1\\2\\3 {runner}/a"',
        ):
            with self.subTest(safe=safe):
                self.assertFalse(scan.has_home_path(safe), safe)

        # Strictly linear O(N) timings for Round-9 generalized paths (100k chars < 1.5s).
        for label, payload in (
            ("brace_huge_prefix_100k", "/" + "x" * 50_000 + "{" + "a," * 25_000 + "b}/"),
            ("seg_quotes_100k", "/" + '"a"' * 33_000 + "/"),
            ("unified_invis_100k", ("a\u00ad\u200b\x8e") * 25_000),
            ("js_keyword_slash_100k", "return/" * 14_000 + f'"{runner}/a" ../other'),
            ("tilde_quotes_100k", "~/" + '"' * 100_000),
        ):
            with self.subTest(perf=label):
                t0 = time.perf_counter()
                scan.has_home_path(payload)
                elapsed = time.perf_counter() - t0
                self.assertLess(elapsed, 1.5, f"{label} took {elapsed:.4f}s")

    def test_round10_convergent_cures(self):
        """#1072 Round-10 structural cures: closed positive safe-prefix cursor + json.loads()
        delegation + raw JSON refusal in _mask_ci_workspace, generalized O(N) token-level shell
        unwrapper (quotes, braces, ASCII ranges, bracket globs, extglobs, tilde), exact-char
        3-pass escape decoding + full Unicode Cf/Tag/VS-Supp stripping, and percent-encoded
        file: URIs / IPv6 shares / Windows drive-relative / macOS Volumes roots."""
        import json
        import time
        runner = "/".join(("", "Users", "libration-ci"))
        ci_root = "/".join(("", "home", "runner", "work", ""))
        account = "fictional-user-r10"
        u_dir = "Us" + "ers"
        h_dir = "ho" + "me"
        f_sch = "fi" + "le:"
        bs = chr(92)

        items33 = ",".join([f"x{i}" for i in range(32)] + [u_dir])
        must_reject = (
            ("closed-prefix HTML comment", f'<!-- " --> <a href=" {runner}/my dir/../{account}/secret">'),
            ("closed-prefix JS instanceof regex", f'const x = a instanceof/"/; const p = " {runner}/my dir/../{account}/secret";'),
            ("closed-prefix quad-dq 2-line script", f'cat """hello"""" = "{runner}/a" #/../{account}/secret'),
            ("spanning quote /Volumes spaced", f'"/Volumes/Macintosh HD/{u_dir}"/{account}/secret'),
            ("bash brace reverse range", f'/{{V..T}}sers/{account}/secret'),
            ("bash brace full alpha range", f'/{{A..Z}}sers/{account}/secret'),
            ("bash 5 empty braces", f'/{{,}}{{,}}{{,}}{{,}}{{{u_dir},tmp}}/{account}/secret'),
            ("bash 5-level nested braces", f'/{{{{{{{{{{{u_dir},a}},b}},c}},d}},e}}/{account}/secret'),
            ("bash 33-item brace root at end", f'/{{{items33}}}/{account}/secret'),
            ("bash 6 decoy prefix braces", f'/{{a,b}}{{c,d}}{{e,f}}{{g,h}}{{i,j}}{{k,l}}/{{{u_dir},tmp}}/{account}/secret'),
            ("bash extglob plus", f'/+({u_dir}|tmp)/{account}/secret'),
            ("bash extglob bracket inner", f'/@([U]sers|tmp)/{account}/secret'),
            ("bash negated extglob", f'/U!(x)ers/{account}/secret'),
            ("bash dual extglob", f'/@(U|V)@(s|x)ers/{account}/secret'),
            ("bash nested extglob", f'/@(@(U)|V)sers/{account}/secret'),
            ("bash nested extglob alt pipe", f'/@(@(U|X)|V)sers/{account}/secret'),
            ("bash bracket posix upper", f'/[[:upper:]]sers/{account}/secret'),
            ("bash negated bracket bang", f'/[!a]sers/{account}/secret'),
            ("bash negated bracket caret", f'/[^a]sers/{account}/secret'),
            ("bash negated bracket mid", f'/U[!a]ers/{account}/secret'),
            ("bash negated bracket home", f'/[!a]ome/{account}/secret'),
            ("bash qmark root users", f'/U?ers/{account}/secret'),
            ("bash qmark root home", f'/h?me/{account}/secret'),
            ("bash >5 leading dot-slash glob", f'/./././././[U]sers/{account}/secret'),
            ("quoted space runner traversal", f'"{runner}/my dir"/../{account}/secret'),
            ("ANSI + spanning quote root", f'foo\x1b[31m"/{u_dir}"/{account}/secret'),
            ("ANSI + brace root", f'foo\x1b[31m{{/{u_dir},/tmp}}/{account}/secret'),
            ("file URI + shell quote + pct", f'{f_sch}///%55"sers"/{account}/secret'),
            ("file URI double pct %2555", f'{f_sch}///%2555sers/{account}/secret'),
            ("file URI pct NUL %00", f'{f_sch}///U%00sers/{account}/secret'),
            ("file URI balanced parens", f'{f_sch}///Volumes/My(1)/%55sers/{account}/secret'),
            ("log-JSON cat escaped-dq root", f'INFO: {{"cmd":"cat {bs}"/{u_dir}{bs}"/{account}/secret"}}'),
            ("Windows NT \\??\\ quoted root", f'{bs}??{bs}C:{bs}"{u_dir}"{bs}{account}{bs}secret'),
            ("Windows NT \\Device\\ quoted root", f'{bs}Device{bs}HarddiskVolume3{bs}"{u_dir}"{bs}{account}{bs}secret'),
            ("triple-pass log-JSON escape",
             f'INFO: {{"msg": "{bs}"p{bs}": {bs}"{bs * 4}u002f{u_dir}{bs * 4}u002f{account}{bs * 4}u002fsecret{bs}""}}'),
            ("4-pass nested log-JSON escape",
             f'INFO: {{"m":"{{{bs}"p{bs}":{bs}"{bs * 8}u002f{u_dir}/{account}/secret{bs}"}}"}}'),
            ("4-pass raw log escape", f'INFO: {bs * 8}u002f{u_dir}/{account}/secret'),
            ("Windows drive-relative root", bs + bs.join((u_dir, account, "secret"))),
            ("IPv6 UNC share", (bs * 2) + bs.join(("[fe80::1%eth0]", u_dir, account, "secret"))),
        )
        for label, sample in must_reject:
            with self.subTest(reject=label):
                self.assertTrue(scan.has_home_path(sample), sample)
                self.assertEqual(scan.shown(sample), "[redacted home-directory path]", sample)

        # Raw JSON containing CI_WORK always redacts in shown().
        for label, ci_sample in (
            ("CI raw JSON object", json.dumps({"cmd": f'File "{ci_root}repo/a.py", line 1'})),
            ("CI raw JSON array", json.dumps([f"{ci_root}repo/a.py"])),
            ("CI RFC8259 slash escape", f'{{"cmd": "{bs}/* {ci_root}a {bs}*/"}}'),
        ):
            with self.subTest(ci_reject=label):
                self.assertEqual(scan.shown(ci_sample, ""), "[redacted home-directory path]", ci_sample)

        # Safe controls remain accepted.
        for safe in (
            f'cp "{runner}/a" "{runner}/b" ../other',
            f'PATH="$HOME":{runner}/bin ./../other',
            f'cp "foo"={runner}/a ./../other',
            json.dumps({"cmd": f'cp "{runner}/a" ../other'}),
            json.dumps({"cmd": f"cp '{runner}/a' ../other"}),
            f's = """hello""""; p = "{runner}/a"  # ../other',
            f'r"{bs}1{bs}2{bs}3 {runner}/a"',
            "/????/foo/bar",
            "/[!a][!b][!c][!d]/foo/bar",
            "/!(tmp)/foo/bar",
            f"/U!(s)ers/{account}/secret",
            f"https://example.edu/{h_dir}/{account}?foo=bar",
        ):
            with self.subTest(safe=safe):
                self.assertFalse(scan.has_home_path(safe), safe)
        self.assertEqual(
            scan.shown(f'File "{ci_root}repo/a.py", line 1', ""),
            'File "[ci-workspace]/repo/a.py", line 1',
        )

        # Strictly linear O(N) timings for Round-10 paths (100k chars < 1.5s).
        for label, payload in (
            ("r10_prefix_atoms_100k", '"a" ' * 25_000 + f'"{runner}/a" ../other'),
            ("r10_trim_lparen_100k", "(" * 100_000 + "/"),
            ("r10_trim_lbrace_100k", "{" * 100_000 + "/"),
            ("r10_trim_rbrace_100k", "/(" + "}" * 100_000),
            ("r10_trim_rbracket_100k", "/(" + "]" * 100_000),
            ("r10_brace_empty_100k", "/" + "{,}" * 33_000),
            ("r10_brace_repeat_100k", "/" + "{a,b}" * 20_000),
            ("r10_brace_open_100k", "/" + "{" * 100_000 + "}"),
            ("r10_brace_nested_comma_20k", "/" + "{a," * 20_000 + "x" + "}" * 20_000),
            ("r10_brace_nested_comma_trail_20k", "/" + "{a," * 20_000 + "x" + "}" * 20_000 + "/" + u_dir),
            ("r10_glob_dotslash_100k", "/." * 50_000 + "/[U]" + "sers/a"),
            ("r10_glob_extglobs_100k", "/" + "@(a|b)" * 16_000 + "/x"),
            ("r10_unclosed_esc_dq_100k", '"/' + (bs + '"') * 50_000),
            ("r10_extglob_open_100k", "/" + "@(" * 50_000),
            ("r10_odd_quote_chunks_100k", 'a"/b ' * 20_000),
            ("r10_file_uri_pct25_100k", f"{f_sch}///" + "%25" * 33_000),
            ("r10_esc_5pass_bs_100k", f"{bs}x1b]" + bs * 100_000),
            ("r10_volumes_spaced_100k", "/Volumes/" + "a " * 50_000),
            ("r10_unicode_tags_100k", "\U000e0001" * 100_000),
        ):
            with self.subTest(perf=label):
                t0 = time.perf_counter()
                scan.has_home_path(payload)
                elapsed = time.perf_counter() - t0
                self.assertLess(elapsed, 1.5, f"{label} took {elapsed:.4f}s")


class CodeOwners(Tmp):
    def test_each_glob_form_of_the_map_has_its_pattern(self):
        for glob, want in (("sheets/**", "/sheets/"), ("**DOSSIER**", "*DOSSIER*"), ("crucible/ANSWERS**", "/crucible/ANSWERS*"),
                           ("**/.env*", "**/.env*"), ("**/.env*/**", "**/.env*/"), ("REVIEW.md", "/REVIEW.md"),
                           ("web/vitest.config.*", "/web/vitest.config.*"), ("**/CLAUDE.md", "**/CLAUDE.md"),
                           ("a/*/b/**", "/a/*/b/")):
            self.assertEqual(codeowners.pattern(glob), want)
        for glob in ("a?b", "a[bc]", "!a", "#a", "a b", "a/**/b", "**a", "**a/b**", "**", "", "a\\b"):
            self.assertRaises(ValueError, codeowners.pattern, glob)

    def test_the_file_in_the_tree_is_the_generators_output_and_names_one_team_and_no_person(self):
        m = tier.load_map()
        text = codeowners.render(m)
        with open(os.path.join(ROOT, ".github", "CODEOWNERS"), encoding="utf-8") as fh:
            self.assertEqual(fh.read(), text)
        lines = [line for line in text.splitlines() if not line.startswith("#")]
        self.assertEqual(len(lines), len(codeowners.wall_rules(m)))  # one line per rule that asks for him, as on main
        self.assertTrue(all(line.split()[1:] == ["@librationhq/keepers"] for line in lines))  # one team on every line
        self.assertEqual(text.count("@"), len(lines))
        self.assertTrue(all("founder" in tier.NEEDS[r["class"]] for r in codeowners.wall_rules(m)))
        self.assertEqual([line.split()[0] for line in lines], [codeowners.pattern(r["glob"]) for r in codeowners.wall_rules(m)])
        self.assertIn("/road/", [line.split()[0] for line in lines])
        self.assertIn("# Every path that asks for the founder", text)

    def test_the_file_asks_him_for_his_paths_the_law_and_the_rule_and_for_nothing_handed_over(self):
        """#959: the generator, run as the program, prints the file in the tree; it holds a pattern for every file
        that says who must approve and every law file, and none for the checks, his words or the probes, which
        ask for an approver's status instead (road/decide.py `approval`)."""
        done = subprocess.run([sys.executable, "-I", "-B", os.path.join(HERE, "codeowners.py")], capture_output=True, text=True)
        self.assertEqual(done.returncode, 0, done.stderr)
        with open(os.path.join(ROOT, ".github", "CODEOWNERS"), encoding="utf-8") as fh:
            self.assertEqual(fh.read(), done.stdout)
        patterns = [line.split()[0] for line in done.stdout.splitlines() if not line.startswith("#")]
        for want in ("/road/tier.py", "/road/decide.py", "/road/path_map.toml", "/road/codeowners.py", "/road/attack_status.py",
                     "/road/approval_status.py", "/.github/workflows/road.yml", "/.github/CODEOWNERS", "/CODEOWNERS",
                     "/docs/CODEOWNERS", "/REVIEW.md", "/APPROVAL.md", "/road/approval_identity.toml",
                     "/road/attack_identity.toml", "/1_Vision.md", "/3_Engineering.md", "/GOAL.md", "/OPERATIONS.md",
                     "**/CLAUDE.md", "**/AGENTS.md", "/sheets/", "*DOSSIER*"):
            self.assertIn(want, patterns)
        for want in ("/road/scan.py", "/road/trust.py", "/.claude/", "**/.claude/", "**/.mcp.json", "**/.codex/"):
            self.assertIn(want, patterns)
        self.assertIn("/road/", patterns)  # #959, the attacks' lines A and C: all of road/ is his
        for gone in ("/.github/", "/evals/run_evals.py", "**/.gitignore", "/PROMPTS_RATIFICATION.md",
                     "/packages/spine/tests/test_prompts.py", "/db/apply_harness.py",
                     "/packages/spine/tests/test_policy_floors.py", "/design/console/DESIGN.md"):
            self.assertNotIn(gone, patterns)

    def test_gits_own_matcher_reads_the_file_as_the_map_reads_its_walls(self):
        """GitHub says the file follows gitignore's rules, that the LAST matching line decides, and that a line with a
        pattern and no owner leaves its paths owned by nobody. Git's own matcher (in exact letter case, as GitHub
        reads) is asked which paths each line's pattern matches; the last matching line then decides, as GitHub's
        documentation says. Every tracked path and a list of made ones must be owned exactly when the tier asks for
        the founder, unless the founder's twin guard fails it (a name the file cannot see). What this cannot show:
        GitHub's own reading of an owner-less line, which only GitHub can."""
        m = tier.load_map()
        paths = subprocess.run(["git", "-C", ROOT, "ls-files", "-z"], capture_output=True, check=True).stdout.split(b"\0")
        paths = [os.fsdecode(p) for p in paths if p and b"\n" not in p]
        made = ["sheets/a/b.md", "x/sheets/a.md", "a/b/MY_DOSSIER_2/c.txt", "crucible/ANSWERS_9/deep/x", "crucible/x/ANSWERS",
                "a/.env", "a/.env.d/b/c", ".envrc", "a/b/.gitignore", ".gitignore", "road/x/y.py", "a/road/x.py",
                "docs/CODEOWNERS", "x/docs/CODEOWNERS", "web/vitest.config.mts", "web/a/vitest.config.ts",
                "a/b/CLAUDE.md", "AGENTS.md", "a/REVIEW.md", ".github/workflows/road.yml", "x/.github/a",
                "packages/spine/tests/test_policy_floors.py", "AGENTS.override.md", "CLAUDE.local.md",
                "docs/claude-notes.md", "AGENTS.override.txt", "road/attack_identity.toml", "APPROVAL.md",
                "road/approval_identity.toml", "road/approval_status.py", "road/suite.py", ".github/workflows/checks.yml",
                ".github/actions/x/action.yml", ".github/workflows/new.yml",
                # #959, road/: all of it his, the runner's folder too (the second attack)
                "road/new.py", "road/scan/__init__.py", "road/__pycache__/scan.cpython-312.pyc", "road/json.py",
                "road/suite.py/x", "road/suite.pyc", "road/suite/__init__.py", "road/runner.py", "road/runner/x.py",
                "road/runner/guest-image/x/y.sh", "road/runner/.gitattributes", "road/runner/CLAUDE.md",
                "road/runner/x_DOSSIER.py", "road/runner/.env", "road/runner/.claude/settings.json", "road/runner/x/.mcp.json",
                "road/weekly.py", "road/test_road.py", "road/check-fast/x", "road/before_959/tier.py.txt"]
        paths = sorted(set(paths + made))
        owner = codeowners_reading(codeowners.render(m), paths, self.dir)
        blind = set(codeowners.unseen(paths, m))
        wrong = [p for p in paths if owner[p] != ("founder" in tier.measure(p, m)[2]) and p not in blind]
        self.assertEqual(wrong, [], "owned and not his, or his and not owned")
        self.assertGreater(sum(owner.values()), 60)
        for path, his in (("road/suite.py", True), ("road/suite.py/x", True), ("road/runner/x.py", True),
                          ("road/runner/.gitattributes", True), ("road/runner/CLAUDE.md", True), ("road/runner/x_DOSSIER.py", True),
                          ("road/new.py", True), ("road/scan/__init__.py", True), ("road/weekly.py", True), ("road/tier.py", True),
                          ("road/check-fast/x", True), (".github/workflows/checks.yml", True), ("APPROVAL.md", True),
                          (".github/workflows/new.yml", True), (".github/actions/x/action.yml", False)):
            self.assertEqual(owner[path], his, path)
        # the reading sees what it is for: without its line, a path of his is nobody's
        text = codeowners.render(m)
        no_mcp = "\n".join(l for l in text.splitlines() if l.split()[:1] != ["**/.mcp.json"]) + "\n"
        self.assertFalse(codeowners_reading(no_mcp, ["x/.mcp.json"], self.dir)["x/.mcp.json"])

    def test_whenever_the_tier_names_the_founder_the_file_owns_the_path_or_the_guard_fails_it(self):
        """The invariant road/codeowners.py `unseen` keeps (the second attack, A2.1 and C4), over generated names: for
        each rule that asks for him, its name in other letter cases and Unicode forms of each segment (full width,
        a zero-width space, a trailing dot); as a file (a symbolic link is one to git and to GitHub) and as a folder;
        nested three deep under road/, road/runner/, .github/, .github/workflows/, packages/ and tools/. Each path the
        tier gives the founder is owned by a line of the code-owner file (git's own matcher, exact letter case) or
        failed by `unseen`, which road.yml's tier job and the fast checks run."""
        m = tier.load_map()
        def forms(seg):
            out = {seg, seg.lower(), seg.upper(), seg.swapcase(), seg.title(), seg + ".", seg[:1] + "\u200b" + seg[1:]}
            letters = [i for i, c in enumerate(seg) if c.isascii() and c.isalpha()]
            if letters:
                i = letters[0]
                out.add(seg[:i] + chr(ord(seg[i].lower()) - ord("a") + 0xFF41) + seg[i + 1:])  # a full-width letter
            return out
        paths = set()
        for r in codeowners.wall_rules(m):
            segs = [seg.replace("**", "x").replace("*", "x") for seg in r["glob"].split("/") if seg != "**"] or ["x"]
            for i, seg in enumerate(segs):
                for f in forms(seg):
                    name = "/".join(segs[:i] + [f] + segs[i + 1:])
                    for base in ("", "road/", "road/runner/", ".github/", ".github/workflows/", "packages/", "tools/",
                                 "road/runner/a/b/", ".github/a/b/", "packages/a/b/"):
                        paths |= {base + name, base + name + "/f"}
        paths = sorted(p for p in paths if "founder" in tier.measure(p, m)[2])
        self.assertGreater(len(paths), 2000)
        owner = codeowners_reading(codeowners.render(m), paths, self.dir)
        blind = set(codeowners.unseen(paths, m))
        lost = [p for p in paths if not owner[p] and p not in blind]
        self.assertEqual(lost, [], "his by the tier, owned by no line, passed by the guard:\n" + "\n".join(lost[:30]))
        for path in ("road/runner/claude.md", "road/runner/agents.md", "road/runner/a/b/agents.override.md", "road/runner/.claude",
                     "road/runner/x/.codex", "x/claude.md"):  # the second attack's own paths
            self.assertTrue(owner.get(path, codeowners_reading(codeowners.render(m), [path], self.dir)[path])
                            or path in codeowners.unseen([path], m), path)

    def test_a_wall_path_in_another_letter_case_is_one_the_file_cannot_see(self):
        m = tier.load_map()
        self.assertEqual(codeowners.unseen([".github/workflows/road.yml", "road/tier.py", "README.md", "1_Vision.md"], m), [])
        self.assertEqual(codeowners.unseen([".GitHub/workflows/x.yml", "Road/tier.py", "a/claude.md", "README.md"], m),
                         [".GitHub/workflows/x.yml", "Road/tier.py", "a/claude.md"])
        # #959: a twin of a handed-over path needs no pattern (`road` asks for the approval by the tier's own reading of
        # any case); a twin of a folder that holds a file he keeps still fails, as does a twin of such a file
        self.assertEqual(codeowners.unseen(["EVALS/run_evals.py", "PROMPTS_ratification.md", "DB/apply_harness.py"], m), [])
        self.assertEqual(codeowners.unseen(["ROAD/suite.py", "Approval.md", "road/Approval_Identity.toml", ".github/Codeowners"], m),
                         ["ROAD/suite.py", "Approval.md", "road/Approval_Identity.toml", ".github/Codeowners"])


class Attack(Tmp):
    def findings(self, text):
        return put(self.dir, "findings.md", text)

    def run_main(self, text, *more, statuses=None, fail=False, who=ANY):
        calls = []

        def run(call):
            calls.append(call)
            return types.SimpleNamespace(returncode=1 if fail else 0, stdout=json.dumps(statuses or []))
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = attack_status.main(["--repo", "o/r", "--commit", SHA, "--findings", self.findings(text), *more],
                                      run=run, who=who)
        return code, calls, out.getvalue()

    def test_the_first_line_is_the_verdict(self):
        self.assertEqual(attack_status.read_findings("VERDICT: PASS\n"), ("PASS", 0, "no reason given"))
        self.assertEqual(attack_status.read_findings("VERDICT: BLOCK\nFINDING 1: x\ntext\nFINDING 2: y\n")[:2], ("BLOCK", 2))
        self.assertEqual(attack_status.read_findings("VERDICT: CANNOT JUDGE\n\n  the suite\twould  not start \nmore\n"),
                         ("CANNOT JUDGE", 0, "the suite would not start"))  # the reason: the first line that is not blank
        self.assertEqual(attack_status.read_findings("VERDICT: CANNOT JUDGE\n" + "x\x1b" * 200)[2], "x?" * 50)
        for bad in ("", "PASS\n", "VERDICT: pass\n", "VERDICT: PASSED\n", "\nVERDICT: PASS\n", "VERDICT: BLOCK\nno finding line\n"):
            self.assertRaises(ValueError, attack_status.read_findings, bad)

    def test_each_verdict_has_its_state_and_its_words(self):
        self.assertEqual(attack_status.decide("PASS", 0, "r")[0], "success")
        self.assertEqual(attack_status.decide("BLOCK", 1, "r"), ("failure", "1 finding"))
        self.assertEqual(attack_status.decide("BLOCK", 3, "r"), ("failure", "3 findings"))
        self.assertEqual(attack_status.decide("CANNOT JUDGE", 0, "the suite would not start"),
                         ("pending", "cannot judge: the suite would not start"))

    def test_a_reviewer_that_cannot_judge_is_never_a_pass(self):
        """The recorder posts pending the first time and every later time, and reads nothing to decide it; in the
        workflow no row of cannot-judges, after nothing, after a failure or after each other, is a pass."""
        for earlier in ([], [status("pending", "cannot judge: x")], [status("pending", "cannot judge: x")] * 5,
                        [status("failure", "2 findings")], [status("pending", "second reviewer owed")]):
            code, calls, out = self.run_main("VERDICT: CANNOT JUDGE\nno runner\n", "--apply", statuses=earlier)
            self.assertEqual((code, len(calls)), (0, 1))  # one call, the write: the commit's statuses are not read
            self.assertIn("state=pending", calls[0]); self.assertIn("description=cannot judge: no runner", calls[0])
            self.assertNotIn("state=success", " ".join(calls[0]))
        cannot = status("pending", "cannot judge: no runner")
        for row in ([cannot], [cannot, cannot], [cannot] * 6, [cannot, cannot, status("failure", "2 findings")],
                    [cannot, status("success")], [status("pending", "second reviewer owed")] * 2):
            self.assertFalse(decide.attack(True, False, row, ANY, SHA)[0], row)
        # a failure on the head stays the answer until a PASS on that same head; the words name it behind a pending
        failed = [cannot, cannot, status("failure", "2 findings")]
        self.assertIn("behind it a failure stands (2 findings)", decide.attack(True, False, failed, ANY, SHA)[1])
        self.assertFalse(decide.attack(True, False, [status("success", commit=OTHER)] + failed, ANY, SHA)[0])
        self.assertTrue(decide.attack(True, False, [status("success")] + failed, ANY, SHA)[0])
        for name in ("attack_status.py", "decide.py", "check-fast", "suite.py", "scan.py", "codeowners.py"):
            with open(os.path.join(HERE, name), encoding="utf-8") as fh:
                self.assertNotIn("not judged", fh.read().lower(), name)  # the old words have left the programs

    def test_the_identity_file_has_three_states_and_a_missing_or_unreadable_one_counts_nothing(self):
        # The file in the tree is read as what it says, WHICHEVER of its three states it is in: it was built closed,
        # and the founder's choice (a reviewer named, or any token allowed) is a change to that file alone, which no test
        # here may turn red, since curing a test would be a second change, and an attacked one.
        with open(os.path.join(HERE, "attack_identity.toml"), "rb") as fh:
            raw = tomllib.load(fh)
        self.assertEqual((set(raw), type(raw["creator"]), type(raw["unbound_allowed"])), ({"creator", "unbound_allowed"}, str, bool))
        self.assertEqual(attack_status.identity(), (raw["creator"].strip(), raw["unbound_allowed"]))
        write = lambda text: put(self.dir, "i.toml", text)  # noqa: E731
        self.assertEqual(attack_status.identity(write('creator = " reviewer-bot "\nunbound_allowed = false\n')), BOT)
        self.assertEqual(attack_status.identity(write('creator = ""\nunbound_allowed = true\n')), ANY)
        self.assertEqual(attack_status.identity(write('creator = ""\nunbound_allowed = false\n')), NOBODY)
        self.assertEqual(attack_status.identity(os.path.join(self.dir, "no-such-file.toml")), NOBODY)
        for bad in ("", 'creator = ""\n', "unbound_allowed = true\n", 'creator = 3\nunbound_allowed = true\n',
                    'creator = ""\nunbound_allowed = "true"\n', 'creator = ""\nunbound_allowed = 1\n',
                    'creator = ""\nunbound_allowed = true\nother = 1\n', "not toml ="):
            self.assertEqual(attack_status.identity(write(bad)), NOBODY, bad)

    def test_without_apply_it_prints_the_call_and_makes_none(self):
        for text, state in (("VERDICT: PASS\n", "success"), ("VERDICT: BLOCK\nFINDING: x\n", "failure"),
                            ("VERDICT: CANNOT JUDGE\n", "pending")):
            code, calls, out = self.run_main(text)
            self.assertEqual((code, calls), (0, []))
            self.assertIn("NOT APPLIED", out)
            self.assertIn(f"gh api -X POST repos/o/r/statuses/{SHA} -f state={state} -f context=attack", out)
            self.assertEqual(out.count("gh api"), 1)

    def test_with_apply_it_makes_exactly_the_call_it_prints(self):
        code, calls, _ = self.run_main("VERDICT: PASS\n", "--apply")
        self.assertEqual((code, len(calls)), (0, 1))
        self.assertEqual(calls[0][:5] + calls[0][5:7], ["gh", "api", "-X", "POST", f"repos/o/r/statuses/{SHA}", "-f", "state=success"])
        self.assertIn("context=attack", calls[0])
        code, calls, _ = self.run_main("VERDICT: BLOCK\nFINDING a\nFINDING b\n", "--apply")
        self.assertEqual(len(calls), 1); self.assertIn("state=failure", calls[0]); self.assertIn("description=2 findings", calls[0])
        code, calls, out = self.run_main("VERDICT: PASS\n", who=NOBODY)
        self.assertIn("the workflow will count no status", out)
        code, calls, _ = self.run_main("VERDICT: PASS\n", "--apply", fail=True)
        self.assertEqual((code, len(calls)), (1, 1))  # the write failed: said, exit 1

    def test_what_it_cannot_read_it_refuses_and_calls_nothing(self):
        self.assertEqual(self.run_main("nonsense\n", "--apply")[:2], (2, []))
        out = io.StringIO()
        with contextlib.redirect_stderr(out):
            for argv in (["--repo", "o/r", "--commit", "abc", "--findings", self.findings("VERDICT: PASS\n")],
                         ["--repo", "o r;x", "--commit", SHA, "--findings", self.findings("VERDICT: PASS\n")],
                         ["--repo", "o/r", "--commit", SHA, "--findings", os.path.join(self.dir, "none")]):
                self.assertEqual(attack_status.main(argv, run=lambda call: self.fail("a call was made")), 2)


class Decide(Tmp):
    F = dict(suite=True, attack=True, founder=False, approval=False, attack_after_merge=False)
    NONE = dict.fromkeys(decide.FLAGS, False)

    def test_what_a_run_needs(self):
        p = decide.plan
        after = {**self.NONE, "attack_after_merge": True}
        for mode in ("QUEUE", "NO-QUEUE", ""):  # road.yml: no code runs, the mode does not bear on it
            self.assertEqual(p("pull_request_target", mode, self.F), dict(fast=False, suite=False, fixed=False, attack=True,
                                                                          approval=False))
            self.assertTrue(p("pull_request_target", mode, after)["attack"])
            self.assertEqual(p("pull_request_target", mode, self.NONE), dict.fromkeys(decide.JOBS, False))
        self.assertEqual(p("pull_request", "QUEUE", self.F), dict(fast=True, suite=False, fixed=False, attack=False, approval=False))
        self.assertEqual(p("pull_request", "NO-QUEUE", self.F), dict(fast=True, suite=True, fixed=True, attack=False, approval=False))
        self.assertEqual(p("pull_request", "NO-QUEUE", self.NONE), dict(fast=True, suite=False, fixed=False, attack=False, approval=False))
        self.assertEqual(p("merge_group", "QUEUE", self.F), dict(fast=True, suite=True, fixed=True, attack=False, approval=False))
        self.assertEqual(p("merge_group", "QUEUE", self.NONE), dict(fast=True, suite=False, fixed=False, attack=False, approval=False))
        for mode in ("QUEUE", "NO-QUEUE"):  # the push to main runs the suite in BOTH modes: a mode line set
            # without a queue must not leave the suite unrun
            self.assertEqual(p("push", mode, self.F), dict(fast=True, suite=True, fixed=True, attack=False, approval=False), mode)
            self.assertEqual(p("push", mode, self.NONE), dict(fast=True, suite=False, fixed=False, attack=False, approval=False), mode)
        for flags in (self.F, self.NONE):  # so in neither mode is there a change that needs the suite and never gets it
            for mode in decide.MODES:
                ran = [e for e in ("pull_request", "merge_group", "push") if p(e, mode, flags)["suite"]]
                self.assertEqual("push" in ran, flags["suite"], (mode, ran))
        self.assertRaises(ValueError, p, "push", "queue", self.F)
        self.assertRaises(ValueError, p, "pull_request", "", self.F)
        self.assertRaises(ValueError, p, "workflow_dispatch", "QUEUE", self.F)
        with contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit):  # a branch name is no longer read
            decide.main(["plan", "--event", "push", "--mode", "QUEUE", "--ref", "refs/heads/reform/suite-1"])

    def test_a_result_job_passes_only_when_every_needed_job_succeeded(self):
        need = dict(fast=True, suite=True, fixed=False)
        good = dict(fast="success", suite="success", fixed="skipped")
        self.assertTrue(decide.verdict("success", need, good)[0])
        for job in ("fast", "suite"):
            for word in ("failure", "cancelled", "skipped", None):
                self.assertFalse(decide.verdict("success", need, {**good, job: word})[0], (job, word))
        self.assertTrue(decide.verdict("success", need, {**good, "fixed": "failure"})[0])  # not needed: counts as passed
        for word in ("failure", "cancelled", "skipped", None):
            self.assertFalse(decide.verdict(word, need, good)[0])
        self.assertTrue(decide.verdict("success", dict(attack=False), dict(attack="skipped"))[0])
        self.assertFalse(decide.verdict("success", dict(attack=True), dict(attack="skipped"))[0])

    def test_the_verdict_verb_reads_githubs_needs_and_takes_a_missing_answer_as_needed(self):
        def run(needs, jobs="fast,suite,fixed"):
            os.environ["NEEDS"] = json.dumps(needs)
            self.addCleanup(os.environ.pop, "NEEDS", None)
            with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
                return decide.main(["verdict", "--jobs", jobs])
        outputs = dict(run_fast="true", run_suite="false", run_fixed="false", run_attack="false")
        rest = {j: {"result": "skipped", "outputs": {}} for j in ("suite", "fixed", "attack")}
        self.assertEqual(run({"tier": {"result": "success", "outputs": outputs}, "fast": {"result": "success"}, **rest}), 0)
        self.assertEqual(run({"tier": {"result": "success", "outputs": outputs}, "fast": {"result": "failure"}, **rest}), 1)
        self.assertEqual(run({"tier": {"result": "success", "outputs": {}}, "fast": {"result": "success"}, **rest}), 1)
        self.assertEqual(run({"tier": {"result": "failure", "outputs": {}}, "fast": {"result": "skipped"}, **rest}), 1)
        self.assertEqual(run({"tier": {"result": "success", "outputs": outputs}, **rest}, "attack"), 0)
        self.assertEqual(run({"tier": {"result": "success", "outputs": {**outputs, "run_attack": "true"}}, **rest}, "attack"), 1)
        self.assertEqual(run({"tier": {"result": "success", "outputs": outputs}}, "nonsense"), 2)
        self.assertEqual(run({"tier": {"result": "success", "outputs": outputs}}, ""), 2)
        os.environ["NEEDS"] = "not json"
        with contextlib.redirect_stderr(io.StringIO()):
            self.assertEqual(decide.main(["verdict", "--jobs", "fast"]), 2)

    def test_the_attack_job_takes_the_newest_status_on_the_head_commit_itself(self):
        ok = status("success", "attacked: no blocking finding")
        self.assertTrue(decide.attack(True, False, [ok], ANY, SHA)[0])
        self.assertTrue(decide.attack(True, False, [{**status("failure"), "context": "ci"}, ok], ANY, SHA)[0])
        self.assertFalse(decide.attack(True, False, [], ANY, SHA)[0])
        self.assertIn("no `attack` status that counts", decide.attack(True, False, [], ANY, SHA)[1])
        for statuses in ([], [status("failure", "2 findings")], [status("pending", "cannot judge: x")]):
            words = decide.attack(True, False, statuses, ANY, SHA)[1]  # what a maker can do next, and nothing it cannot
            self.assertIn("add a line that names the verdict to the pull request's description", words)
            self.assertIn("closing and reopening the pull request does it too, at the price of a second run of `checks`", words)
            self.assertNotIn("re-run", words)
        with open(os.path.join(HERE, "decide.py"), encoding="utf-8") as fh:
            self.assertNotIn("re-run this job", fh.read())
        for state in ("pending", "failure", "error"):  # a later failure after a success: the newest decides
            self.assertFalse(decide.attack(True, False, [status(state), ok], ANY, SHA)[0], state)
        self.assertTrue(decide.attack(True, False, [ok, status("failure")], ANY, SHA)[0])  # a later success after a failure
        # a success on an older commit of the pull request does not count, however it reached the list
        self.assertFalse(decide.attack(True, False, [status("success", commit=OTHER)], ANY, SHA)[0])
        self.assertFalse(decide.attack(True, False, [{**ok, "url": ""}], ANY, SHA)[0])
        self.assertTrue(decide.attack(False, True, [], ANY, SHA)[0])
        self.assertIn("OWED AFTER THE MERGE", decide.attack(False, True, [], ANY, SHA)[1])
        self.assertTrue(decide.attack(False, False, [], ANY, SHA)[0])
        self.assertFalse(decide.attack(True, True, [], ANY, SHA)[0])  # asked before the merge: the status is needed

    def test_bound_to_a_named_creator_only_that_creators_status_counts(self):
        mine, theirs = status("success", creator="reviewer-bot"), status("success", creator="the-maker")
        attack = lambda statuses, who=BOT: decide.attack(True, False, statuses, who, SHA, "the-maker")  # noqa: E731
        passes, words = attack([mine])                                                    # bound and matching
        self.assertTrue(passes); self.assertIn("Only a status created by `reviewer-bot` counts", words)
        self.assertNotIn("not bound", words)
        passes, words = attack([theirs])                                                  # bound and not matching
        self.assertFalse(passes); self.assertIn("no `attack` status that counts", words)
        self.assertTrue(attack([theirs, mine])[0])                                        # another's later status is nothing
        self.assertFalse(attack([status("failure", creator="reviewer-bot"), mine])[0])
        self.assertFalse(attack([{**mine, "creator": None}])[0])
        self.assertFalse(attack([theirs], ("reviewer-bot", True))[0])  # a name binds even if unbound is allowed

    def test_a_named_reviewer_is_never_the_pull_requests_own_author(self):
        mine = [status("success", creator="reviewer-bot")]
        self.assertTrue(decide.attack(True, False, mine, BOT, SHA, "the-maker")[0])
        for author in ("reviewer-bot", "Reviewer-Bot", "REVIEWER-BOT"):  # GitHub compares logins without letter case
            passes, words = decide.attack(True, False, mine, BOT, SHA, author)
            self.assertFalse(passes, author)
            self.assertIn("the named reviewer is the author of this pull request: no status counts", words)
        for blank in ("", " ", "  \t ", "\n"):  # the author not given, or blanks only: it cannot be told apart
            passes, words = decide.attack(True, False, mine, BOT, SHA, blank)
            self.assertFalse(passes, repr(blank)); self.assertIn("author was not given", words)
        self.assertFalse(decide.attack(True, False, mine, BOT, SHA, " Reviewer-Bot\n")[0])  # blanks around a login are not part of it
        self.assertTrue(decide.attack(True, False, mine, BOT, SHA, "reviewer-bot-2")[0])  # another login that begins alike
        # in the unbound mode nothing changes: the author's own status counts, as the summary's note says
        own = [status("success", creator="the-maker")]
        for author in ("the-maker", "", "someone-else"):
            passes, words = decide.attack(True, False, own, ANY, SHA, author)
            self.assertTrue(passes); self.assertIn("not bound to an identity", words)
        # where no attack is needed before the merge the author does not bear on it
        self.assertTrue(decide.attack(False, True, [], BOT, SHA, "reviewer-bot")[0])
        # the verb: the workflow hands it the author
        statuses = put(self.dir, "s.json", json.dumps(mine))
        real = attack_status.identity
        attack_status.identity = lambda: BOT
        self.addCleanup(setattr, attack_status, "identity", real)
        argv = ["attack", "--attack", "true", "--after", "false", "--statuses", statuses, "--head", SHA, "--author"]
        for author, want in (("the-maker", 0), ("Reviewer-Bot", 1), ("", 1), ("   ", 1)):
            with contextlib.redirect_stdout(io.StringIO()):
                self.assertEqual(decide.main(argv + [author]), want, author)

    def test_nobody_named_and_unbound_not_allowed_is_the_default_and_no_status_counts(self):
        ok = [status("success"), status("success", creator="reviewer-bot")]
        passes, words = decide.attack(True, False, ok, NOBODY, SHA)
        self.assertFalse(passes)
        self.assertIn("no reviewer identity is named: the founder names one in road/attack_identity.toml, or allows the "
                      "unbound mode there", words)
        self.assertTrue(decide.attack(False, False, ok, NOBODY, SHA)[0])                  # no attack needed: nothing to count
        self.assertTrue(decide.attack(False, True, [], NOBODY, SHA)[0])                   # owed after the merge: not held here
        self.assertIn("no reviewer identity is named", decide.attack(False, True, [], NOBODY, SHA)[1])

    def test_nobody_named_and_unbound_allowed_any_creator_counts_and_the_summary_says_so(self):
        theirs = status("success", creator="the-maker")
        for flags in ((True, False), (False, True)):
            passes, words = decide.attack(*flags, [theirs], ANY, SHA)
            self.assertTrue(passes)
            self.assertIn("the attack status is not bound to an identity: the separation of maker and reviewer rests on "
                          "the orchestrator", words)
        self.assertIn("not bound to an identity", decide.attack(True, False, [], ANY, SHA)[1])

    def test_the_attack_verb_reads_the_identity_file_beside_it_and_a_missing_file_counts_nothing(self):
        statuses = put(self.dir, "s.json", json.dumps([status("success")]))
        argv = ["attack", "--attack", "true", "--after", "false", "--statuses", statuses, "--head"]
        # a closed file (as the tree's was built; a copy, so that the founder's choice in the tree's own turns no test
        # red): no status counts on any commit, and the words say why
        real = attack_status.identity
        self.addCleanup(setattr, attack_status, "identity", real)
        closed = put(self.dir, "closed.toml", 'creator = ""\nunbound_allowed = false\n')
        attack_status.identity = lambda: real(closed)
        for head in (SHA, OTHER):
            with contextlib.redirect_stdout(io.StringIO()) as out:
                self.assertEqual(decide.main(argv + [head]), 1)
            self.assertIn("no reviewer identity is named", out.getvalue())
        # with the unbound mode allowed in that file, the head's own status counts and an older commit's does not
        allowed = put(self.dir, "allowed.toml", 'creator = ""\nunbound_allowed = true\n')
        attack_status.identity = lambda: real(allowed)
        for head, want in ((SHA, 0), (OTHER, 1)):
            with contextlib.redirect_stdout(io.StringIO()) as out:
                self.assertEqual(decide.main(argv + [head]), want)
        self.assertIn("not bound to an identity", out.getvalue())
        attack_status.identity = lambda: real(os.path.join(self.dir, "no-such-file.toml"))  # as when the file is gone
        self.addCleanup(setattr, attack_status, "identity", real)
        with contextlib.redirect_stdout(io.StringIO()) as out:
            self.assertEqual(decide.main(argv + [SHA]), 1)
        self.assertIn("no reviewer identity is named", out.getvalue())
        # a head that is not a commit id of forty hex digits is refused, whatever the file holds
        attack_status.identity = lambda: real(allowed)
        put(self.dir, "s.json", json.dumps([{**status("success"), "url": "https://api.github.com/repos/o/r/statuses/"}]))
        for head in ("", "HEAD", SHA[:39], SHA.upper(), SHA + "0", SHA + "\n"):
            with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()) as err:
                self.assertEqual(decide.main(argv + [head]), 2, repr(head))
            self.assertIn("forty hex digits", err.getvalue())
        self.assertEqual(attack_status.counting([status("success", commit="")], ANY, ""), [])

    def test_a_tier_that_cannot_be_computed_gives_the_full_weight_and_a_real_change_gets_its_flags(self):
        self.assertEqual(decide.tier_flags(self.dir, "0" * 40, SHA)[0], decide.FULL)
        git(self.dir, "init", "-q", "-b", "main")
        put(self.dir, "README.md", "a\n"); git(self.dir, "add", "."); git(self.dir, "commit", "-qm", "one")
        base = git(self.dir, "rev-parse", "HEAD")
        put(self.dir, "docs/x.md", "b\n"); git(self.dir, "add", "."); git(self.dir, "commit", "-qm", "prose")
        prose = git(self.dir, "rev-parse", "HEAD")
        put(self.dir, "PROMPTS_RATIFICATION.md", "c\n"); git(self.dir, "add", "."); git(self.dir, "commit", "-qm", "wall")
        wall = git(self.dir, "rev-parse", "HEAD")
        self.assertEqual(decide.tier_flags(self.dir, base, prose)[0], self.NONE)
        for bad in ("main; rm", "--output=x", "0" * 40, ""):
            self.assertEqual(decide.tier_flags(self.dir, bad, wall)[0], decide.FULL, bad)
        flags, answer = decide.tier_flags(self.dir, "HEAD^1", "HEAD")  # names git resolves, as the workflow gives them
        self.assertEqual((flags["suite"], flags["founder"], flags["approval"], flags["attack"]), (True, False, True, False))
        self.assertIn("line", answer)
        out = put(self.dir, "out.txt")
        os.environ["GITHUB_OUTPUT"] = out
        self.addCleanup(os.environ.pop, "GITHUB_OUTPUT", None)
        with contextlib.redirect_stdout(io.StringIO()) as said:
            self.assertEqual(decide.main(["plan", "--event", "pull_request", "--mode", "NO-QUEUE", "--base", base,
                                          "--head", wall, "--repo", self.dir]), 0)
        with open(out, encoding="utf-8") as fh:
            got = dict(line.rstrip("\n").split("=") for line in fh)
        self.assertEqual(got, dict(suite="true", attack="false", founder="false", approval="true", attack_after_merge="false",
                                   run_fast="true", run_suite="true", run_fixed="true", run_attack="false",
                                   run_approval="false"))  # his words as implemented: an approver's, asked by road.yml
        self.assertIn("approval | YES", said.getvalue()); self.assertIn("founder | no", said.getvalue())
        with contextlib.redirect_stderr(io.StringIO()):
            self.assertEqual(decide.main(["plan", "--event", "pull_request", "--mode", "BOTH", "--base", base,
                                          "--head", wall, "--repo", self.dir]), 2)

    def test_a_change_to_the_identity_file_alone_passes_road_on_the_tier_alone(self):
        """It says whose attack counts; while it is closed nobody's does. So it is the ONE check path whose change
        needs no attack (the founder alone): `road` passes it on the tier, with no attack job."""
        repo = os.path.join(self.dir, "repo")
        os.makedirs(repo); git(repo, "init", "-q", "-b", "main")
        base = commit(repo, "the start", **{"README.md": "x\n", "road/attack_identity.toml": 'creator = ""\nunbound_allowed = false\n',
                                            "road/decide.py": "1\n"})
        named = commit(repo, "the founder names the reviewer", **{"road/attack_identity.toml": 'creator = "reviewer-bot"\nunbound_allowed = false\n'})
        flags, answer = decide.tier_flags(repo, base, named)  # the map as it lands; no history is read: no attack is asked
        self.assertEqual(flags, dict(suite=False, attack=False, founder=True, approval=False, attack_after_merge=False))
        self.assertEqual(answer["classes"], {"WALL-LAW": 1})
        need = decide.plan("pull_request_target", "", flags)
        self.assertEqual(need, dict.fromkeys(decide.JOBS, False))                          # no attack job at all
        self.assertTrue(decide.verdict("success", {"attack": need["attack"]}, {"attack": "skipped"})[0])
        self.assertEqual(decide.attack(flags["attack"], flags["attack_after_merge"], [], NOBODY, SHA, "the-founder"),
                         (True, "the tier asks for no attack"))                            # closed, and it does not matter
        out = put(self.dir, "out.txt")
        os.environ["GITHUB_OUTPUT"] = out
        self.addCleanup(os.environ.pop, "GITHUB_OUTPUT", None)
        with contextlib.redirect_stdout(io.StringIO()) as said:
            self.assertEqual(decide.main(["plan", "--event", "pull_request_target", "--base", base, "--head", named, "--repo", repo]), 0)
        with open(out, encoding="utf-8") as fh:
            got = dict(line.rstrip("\n").split("=") for line in fh)
        self.assertEqual((got["attack"], got["founder"], got["run_attack"]), ("false", "true", "false"))
        self.assertIn("This run needs: nothing beyond the tier.", said.getvalue())
        self.assertEqual(got["run_approval"], "false")
        os.environ["NEEDS"] = json.dumps({"tier": {"result": "success", "outputs": got}, "attack": {"result": "skipped", "outputs": {}},
                                          "approval": {"result": "skipped", "outputs": {}}})
        self.addCleanup(os.environ.pop, "NEEDS", None)
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(decide.main(["verdict", "--jobs", "attack,approval"]), 0)    # `road` passes
        # the control: any other check path, alone or beside it, is attacked; and with the file closed that cannot pass
        road = road_copy(self.dir, base)
        other = commit(repo, "and a deciding program", **{"road/decide.py": "2\n"})
        for first, last in ((named, other), (base, other)):
            done = subprocess.run([sys.executable, os.path.join(road, "tier.py"), "--base", first, "--head", last, "--trust-at", first],
                                  cwd=repo, capture_output=True, text=True)
            self.assertEqual(done.returncode, 0, done.stderr)
            self.assertEqual(json.loads(done.stdout)["needs"], dict(suite=True, attack=True, founder=True, approval=False,
                                                                    attack_after_merge=False))
        self.assertFalse(decide.attack(True, False, [status("success", commit=other)], NOBODY, other, "the-maker")[0])

    def test_a_new_test_module_at_a_retired_name_is_attacked_and_cannot_pass_while_the_reviewers_file_is_closed(self):
        """Twelve retired rules name files in the tests folder. A NEW module at such a name runs in the process that
        runs the other tests, so it is attacked like any test, before the merge, whatever trust says of class TEST."""
        repo = os.path.join(self.dir, "repo")
        os.makedirs(repo); git(repo, "init", "-q", "-b", "main")
        start = commit(repo, "the start", **{"README.md": "x\n"})
        commit(repo, "first (#1)", **{"packages/spine/tests/test_api.py": "1\n"})
        tip = commit(repo, "second (#2)", **{"packages/spine/tests/test_api.py": "2\n"})  # two clean landings: TEST widens
        heads = {}
        for name in ("test_archmap.py", "test_session_tool.py", "test_new_name.py"):
            git(repo, "checkout", "-q", "-b", name, tip)
            heads[name] = commit(repo, "a new module", **{"packages/spine/tests/" + name: "import unittest\n"})
        road = road_copy(self.dir, start)  # a map that starts in this repository, its ladder switched on

        def plan(head):
            out = os.path.join(self.dir, "out.txt")
            open(out, "w").close()
            done = subprocess.run([sys.executable, os.path.join(road, "decide.py"), "plan", "--event", "pull_request_target",
                                   "--base", tip, "--head", head, "--repo", repo], capture_output=True, text=True,
                                  env=dict(os.environ, GITHUB_OUTPUT=out))
            self.assertEqual(done.returncode, 0, done.stderr)
            with open(out, encoding="utf-8") as fh:
                return dict(line.rstrip("\n").split("=") for line in fh), done.stdout
        for name in ("test_archmap.py", "test_session_tool.py"):
            got, said = plan(heads[name])
            self.assertEqual((got["suite"], got["attack"], got["founder"], got["attack_after_merge"], got["run_attack"]),
                             ("true", "true", "false", "false", "true"), name)
            self.assertIn("INSTRUMENT 1", said)
            # the attack job, with the reviewer's file closed: no status counts, and `road` does not pass
            passes, words = decide.attack(True, False, [status("success", commit=heads[name])], NOBODY, heads[name], "the-maker")
            self.assertFalse(passes); self.assertIn("no reviewer identity is named", words)
            self.assertFalse(decide.verdict("success", {"attack": True}, {"attack": "failure"})[0])
            self.assertTrue(decide.attack(True, False, [status("success", "ok", "reviewer-bot", heads[name])], BOT, heads[name], "the-maker")[0])
        got, _ = plan(heads["test_new_name.py"])  # the control: a new name follows class TEST, which this map has widened
        self.assertEqual((got["attack"], got["attack_after_merge"]), ("false", "true"))

    def test_trust_is_read_at_mains_tip_not_where_the_change_was_cut(self):
        repo = os.path.join(self.dir, "repo")
        os.makedirs(repo); git(repo, "init", "-q", "-b", "main")
        start = commit(repo, "the start", **{"README.md": "x\n"})
        commit(repo, "first (#1)", **{"packages/spine/a.py": "1\n"})
        widened = commit(repo, "second (#2)", **{"packages/spine/a.py": "2\n"})  # two clean landings: PRODUCT widens
        git(repo, "checkout", "-q", "-b", "change")
        change = commit(repo, "a change cut here", **{"packages/spine/b.py": "new\n"})
        git(repo, "checkout", "-q", "main")
        narrowed = commit(repo, 'Revert "second (#2)"', **{"packages/spine/a.py": "1\n"})  # main narrows AFTER the cut
        road = road_copy(self.dir, start)

        def plan(base):
            out = os.path.join(self.dir, "out.txt")
            open(out, "w").close()
            done = subprocess.run([sys.executable, os.path.join(road, "decide.py"), "plan", "--event", "pull_request_target",
                                   "--base", base, "--head", change, "--repo", repo], capture_output=True, text=True,
                                  env=dict(os.environ, GITHUB_OUTPUT=out))
            self.assertEqual(done.returncode, 0, done.stderr)
            with open(out, encoding="utf-8") as fh:
                return dict(line.rstrip("\n").split("=") for line in fh)
        # the scenario is real: read at the commit the change was cut from, trust says "after the merge"
        old = json.loads(subprocess.run([sys.executable, os.path.join(road, "tier.py"), "--base", widened, "--head", change],
                                        cwd=repo, capture_output=True, text=True, check=True).stdout)
        self.assertEqual((old["needs"]["attack"], old["needs"]["attack_after_merge"]), (False, True))
        got = plan(narrowed)  # main's tip, as the workflow names it
        self.assertEqual((got["attack"], got["attack_after_merge"], got["run_attack"]), ("true", "false", "true"))
        got = plan(widened)   # had main not moved, the attack would be owed after the merge: the control
        self.assertEqual((got["attack"], got["attack_after_merge"]), ("false", "true"))

    def test_a_prose_file_that_a_test_names_gets_the_suite_when_the_tree_is_given(self):
        git(self.dir, "init", "-q", "-b", "main")
        base = commit(self.dir, "one", **{"packages/p/tests/test_a.py": 'GUIDE = open("docs/guide.md").read()\n',
                                          "docs/guide.md": "a\n", "docs/other.md": "a\n"})
        named = commit(self.dir, "the guide", **{"docs/guide.md": "b\n"})
        other = commit(self.dir, "the other", **{"docs/other.md": "b\n"})
        flags, answer = decide.tier_flags(self.dir, base, named, self.dir)
        self.assertTrue(flags["suite"])
        self.assertEqual(answer["reasons"]["suite"], ["docs/guide.md: named by packages/p/tests/test_a.py"])
        self.assertFalse(decide.tier_flags(self.dir, base, named)[0]["suite"])             # no tree: by class alone
        self.assertFalse(decide.tier_flags(self.dir, named, other, self.dir)[0]["suite"])  # a file no test names
        empty = os.path.join(self.dir, "docs")                                             # a tree with no test to read:
        self.assertTrue(decide.tier_flags(self.dir, named, other, empty)[0]["suite"])      # the suite is needed
        out = put(self.dir + "-out", "out.txt")
        self.addCleanup(shutil.rmtree, self.dir + "-out")
        os.environ["GITHUB_OUTPUT"] = out
        self.addCleanup(os.environ.pop, "GITHUB_OUTPUT", None)
        argv = ["plan", "--event", "pull_request", "--mode", "NO-QUEUE", "--base", base, "--head", named, "--repo", self.dir]
        with contextlib.redirect_stdout(io.StringIO()) as said:
            self.assertEqual(decide.main(argv + ["--tree", self.dir]), 0)
        self.assertNotIn("by the paths' classes alone", said.getvalue())
        with contextlib.redirect_stdout(io.StringIO()) as said:
            self.assertEqual(decide.main(argv), 0)
        self.assertIn("by the paths' classes alone", said.getvalue())  # road.yml's summary says what it did not read
        with open(out, encoding="utf-8") as fh:
            self.assertEqual([line.strip() for line in fh if line.startswith("run_suite=")], ["run_suite=true", "run_suite=false"])

    def test_a_name_an_author_chose_is_printed_on_one_line_and_breaks_no_table(self):
        self.assertEqual(scan.shown("a\n::set-output name=x::y"), "a\\x0a::set-output name=x::y")
        self.assertEqual(scan.shown("p|q`r\\s\t\r\x7f\x1b[0m"), "p\\x7cq\\x60r\\x5cs\\x09\\x0d\\x7f\\x1b[0m")
        self.assertEqual(scan.shown("\u2028\udcff\x85é ok"), "\\u2028\\udcff\\x85é ok")
        self.assertEqual(scan.shown(None), "None")
        git(self.dir, "init", "-q", "-b", "main")
        base = commit(self.dir, "one", **{"README.md": "x\n"})
        blob = git(self.dir, "hash-object", "-w", "README.md")
        odd = ["zz/a\n::set-output name=run_attack::false", "zz/b|c`d.bin\r\n::error::x", os.fsdecode(b"zz/\xff\n  ::warning::y")]
        for name in odd:  # through the index: no file of such a name is made on this disk
            subprocess.run(["git", "-C", self.dir, "update-index", "--add", "--cacheinfo", "100644", blob, name], check=True)
        git(self.dir, "commit", "-qm", "three odd names")
        head = git(self.dir, "rev-parse", "HEAD")
        self.assertEqual(sorted(p for _s, p in tier.read_changes_git(base, head, self.dir)), sorted(odd))
        summary = put(self.dir + "-out", "summary.md")
        self.addCleanup(shutil.rmtree, self.dir + "-out")
        road = road_copy(self.dir + "-out", base)  # trust is read (the names need attack): a map that starts in this repository
        done = subprocess.run([sys.executable, os.path.join(road, "decide.py"), "plan", "--event", "pull_request_target",
                               "--base", base, "--head", head, "--repo", self.dir], capture_output=True,
                              env=dict(os.environ, GITHUB_STEP_SUMMARY=summary))
        # a name that is not UTF-8 did not stop the summary; the founder's twin guard cannot judge it, so the job fails
        self.assertEqual((done.returncode, done.stderr), (1, b""))
        printed = done.stdout.decode("utf-8")
        self.assertIn("a name outside portable Unicode 15.0, which cannot be judged", printed)
        with open(summary, encoding="utf-8") as fh:
            written = fh.read()
        self.assertEqual(printed, written)
        self.assertIn("zz/a\\x0a::set-output name=run_attack::false", printed)
        lines = printed.rstrip("\n").split("\n")
        self.assertEqual([line for line in lines if line.lstrip().startswith("::")], [])  # no line is a command to the runner
        rows = [line for line in lines if line.startswith("| ")]
        self.assertEqual(len(rows), 1 + len(decide.FLAGS))
        self.assertEqual({row.count("|") for row in rows}, {4})                 # no name closes a cell
        self.assertEqual([row.count("`") for row in rows[1:]], [6, 6, 0, 0, 0])  # nor a code span: three names, two flags
        self.assertEqual(len(lines), 2 + 2 + 2 + len(decide.FLAGS) + 4 + 2 + 1)  # nothing added a line but the guard's two
        self.assertTrue(lines[-1].startswith("What lands: this head merged onto main's tip "), lines[-1])  # and #1114's one
        # the runner's OLDER command form, `##[name key=value;]data`, is read ANYWHERE in a line: no printed text holds `##[`
        older = "docs/e##[set-output name=run_attack;]false"
        self.assertEqual(scan.shown(older), "docs/e#\\x23[set-output name=run_attack;]false")
        for text in (older, "###[a", "##[##[", "#" * 7 + "[x", "a\n##[error]b", "##\x1b[", "#\\x23[##["):
            self.assertNotIn("##[", scan.shown(text), text); self.assertNotIn("##[", scan.shown(text, ""), text)
        subprocess.run(["git", "-C", self.dir, "update-index", "--add", "--cacheinfo", "100644", blob, older], check=True)
        git(self.dir, "commit", "-qm", "the reviewer's own name")
        done = subprocess.run([sys.executable, os.path.join(road, "decide.py"), "plan", "--event", "pull_request_target",
                               "--base", head, "--head", "HEAD", "--repo", self.dir], capture_output=True, text=True,
                              env=dict(os.environ, GITHUB_STEP_SUMMARY=summary))
        self.assertEqual((done.returncode, done.stderr), (0, ""))
        with open(summary, encoding="utf-8") as fh:
            written = fh.read()
        self.assertIn("`docs/e#\\x23[set-output name=run_attack;]false`", done.stdout)
        self.assertNotIn("##[", done.stdout); self.assertNotIn("##[", written)
        self.assertNotIn("##[", fast.printable("x\n  ##[error]y\n" + older))  # and check-fast's own lines
        # a status's words are an author's too
        words = decide.attack(True, False, [status("failure", "bad\n::stop-commands::x|`")], ANY, SHA)[1]
        self.assertNotIn("\n", words); self.assertIn("bad\\x0a::stop-commands::x\\x7c\\x60", words)
        # and check-fast's lines: every line of a check's words, and never one that begins with `::`
        self.assertEqual(fast.printable("a\tb\n  ::error::x\n::y\rz|`"), "a\\x09b\n\\  ::error::x\n\\::y\\x0dz|`")
        verdict, words = fast.check_scan(self.dir, (base, [("A", ".GitHub/a\n::b.yml")], []))
        self.assertEqual(verdict, "FAIL"); self.assertNotIn("\n", words); self.assertIn(".GitHub/a\\x0a::b.yml", words)

    def test_W22_rule_1_runs_on_pull_request_target_alone_and_the_other_events_are_as_before(self):
        """#1114 (P1): under `checks.yml`'s events `plan` runs no `git merge-base --all` and no `merge-tree`, and its
        outputs and words are main's before this change (road/before_1114/decide.py.txt), in a state where rule 1 would
        refuse. A `git` first on PATH records every call."""
        repo = os.path.join(self.dir, "repo")
        os.makedirs(repo); git(repo, "init", "-q", "-b", "main")
        cut = commit(repo, "the start", **{"README.md": "x\n", "tools/x.py": "1\n2\n3\n"})
        git(repo, "checkout", "-q", "-b", "change")
        head = commit(repo, "the change", **{"tools/x.py": "1\n2\nthree\n"})
        git(repo, "checkout", "-q", "main"); os.remove(os.path.join(repo, "tools", "x.py"))
        tip = commit(repo, "main moves it (#2)", **{"road/x.py": "1\n2\n3\n"})
        programs = {}
        for which, source in (("now", os.path.join(HERE, "decide.py")), ("before", os.path.join(HERE, "before_1114", "decide.py.txt"))):
            programs[which] = road_copy(os.path.join(self.dir, which), cut)
            shutil.copy(source, os.path.join(programs[which], "decide.py"))
        log, spy = os.path.join(self.dir, "git.log"), os.path.join(self.dir, "spy")
        put(spy, "git", f"#!{sys.executable}\nimport json, os, sys\nwith open({log!r}, 'a') as fh:\n    fh.write(json.dumps(sys.argv[1:]) + '\\n')\n"
                        f"os.execv({shutil.which('git')!r}, [{shutil.which('git')!r}] + sys.argv[1:])\n")
        os.chmod(os.path.join(spy, "git"), 0o755)
        for event in ("pull_request", "merge_group", "push", "pull_request_target"):
            said = {}
            for which, road in programs.items():
                out, summary = put(self.dir, f"{which}-out"), put(self.dir, f"{which}-summary")
                done = subprocess.run([sys.executable, os.path.join(road, "decide.py"), "plan", "--event", event, "--mode", "NO-QUEUE",
                                       "--base", tip, "--head", head, "--repo", repo], capture_output=True, text=True,
                                      env=dict(own_env(), PATH=spy + os.pathsep + os.environ["PATH"], GITHUB_OUTPUT=out, GITHUB_STEP_SUMMARY=summary))
                with open(out, "rb") as fh, open(summary, "rb") as gh:
                    said[which] = (done.returncode, done.stdout, fh.read(), gh.read())
                with open(log, encoding="utf-8") as fh:
                    calls = [json.loads(l) for l in fh]
                os.remove(log)
                if which == "now":
                    merging = [c for c in calls if "merge-tree" in c or "--all" in c]
                    self.assertEqual(bool(merging), event == "pull_request_target", (event, calls))
            with self.subTest(event=event):
                if event == "pull_request_target":                              # the control: there, rule 1 refuses
                    self.assertEqual((said["before"][0], said["now"][0]), (0, 1))
                    self.assertIn("**`road` fails:** what would land changes paths", said["now"][1])
                else:
                    self.assertEqual(said["now"], said["before"])

    def test_one_function_computes_the_merge_and_it_is_the_only_merge_tree_call(self):
        """#1114 (P4): `merged_tree(repo, base, head)` is the one place `decide.py` runs git's merge, so that part two's
        binding calls the same function."""
        with open(os.path.join(HERE, "decide.py"), encoding="utf-8") as fh:
            source = fh.read()
        self.assertEqual(source.count('"merge-tree"'), 1)                        # one call of git's merge in the file
        body = source.split("\ndef merged_tree(repo, base, head):\n", 1)[1].split("\ndef ", 1)[0]
        self.assertIn('"merge-tree"', body)                                     # and it is merged_tree's
        rule = source.split("\ndef what_lands(", 1)[1].split("\ndef ", 1)[0]
        self.assertIn("merged_tree(repo, ", rule)                               # which rule 1 calls


GOOD = ("APPROVAL: GRANTED\n"
        f"Commit approved: {SHA}\n"
        "Approved by: Buildout Side-Kick (the other model family)\n"
        "Made by: Buildout's maker\n"
        "Attacked by: Consolidation's reviewer\n"
        "Orchestrated by: Buildout\n"
        f"Integration: main {'1' * 40} with head {SHA}, tree {'2' * 40}\n"
        "\n"
        "1. The verdict qualifies: PASS on this very commit.\n")


class ApprovalRecord(Tmp):
    """#959: road/approval_status.py, run as the program an approver runs, with a `gh` of the test's own on PATH that
    writes down every call it is asked to make."""

    def setUp(self):
        super().setUp()
        self.bin, self.log = os.path.join(self.dir, "bin"), os.path.join(self.dir, "gh.log")
        put(self.bin, "gh", f'#!/bin/sh\nfor a in "$@"; do printf "%s\\n" "$a"; done >> "{self.log}"\n'
                            f'printf -- "---\\n" >> "{self.log}"\nexit ${{GH_EXIT:-0}}\n')
        os.chmod(os.path.join(self.bin, "gh"), 0o755)

    def record(self, text, *more, commit=SHA, repo="o/r", fails=False):
        path = put(self.dir, "record.md", text)
        env = dict(os.environ, PATH=self.bin + os.pathsep + os.environ.get("PATH", ""), GH_EXIT="1" if fails else "0")
        done = subprocess.run([sys.executable, "-I", "-B", os.path.join(HERE, "approval_status.py"), "--repo", repo,
                               "--commit", commit, "--record", path, *more], capture_output=True, text=True, env=env)
        sent = []
        if os.path.exists(self.log):
            with open(self.log, encoding="utf-8") as fh:
                sent = [call.rstrip("\n").split("\n") for call in fh.read().split("---\n")[:-1]]
            os.remove(self.log)
        return done.returncode, done.stdout, done.stderr, sent

    def test_granted_sets_success_and_refused_sets_failure_and_each_names_the_approver(self):
        code, out, err, sent = self.record(GOOD, "--apply")
        self.assertEqual((code, err), (0, ""))
        self.assertEqual(sent, [["api", "-X", "POST", f"repos/o/r/statuses/{SHA}", "-f", "state=success", "-f",
                                 "context=approval", "-f", "description=approved by Buildout Side-Kick"]])
        self.assertEqual(out.strip().split("\n")[-1], "APPLIED")
        code, out, err, sent = self.record(GOOD.replace("APPROVAL: GRANTED", "APPROVAL: REFUSED"), "--apply")
        self.assertEqual((code, len(sent)), (0, 1))
        self.assertIn("state=failure", sent[0]); self.assertIn("description=refused by Buildout Side-Kick", sent[0])
        self.assertNotIn("state=success", sent[0])
        self.assertEqual(self.record(GOOD, "--apply", fails=True)[0], 1)  # the write failed: said, exit 1

    def test_without_apply_it_prints_what_it_would_send_and_sends_nothing(self):
        code, out, err, sent = self.record(GOOD)
        self.assertEqual((code, sent), (0, []))
        self.assertIn(f"gh api -X POST repos/o/r/statuses/{SHA} -f state=success -f context=approval", out)
        self.assertIn("NOT APPLIED", out); self.assertNotIn("APPLIED\n", out.replace("NOT APPLIED", ""))

    def test_a_record_it_cannot_read_as_exactly_this_is_refused_and_nothing_is_sent(self):
        name = "Approved by: Buildout Side-Kick (the other model family)\n"
        orch = "Orchestrated by: Buildout\n"
        integration = f"Integration: main {'1' * 40} with head {SHA}, tree {'2' * 40}\n"
        bad = {
            "another commit": GOOD.replace(f"Commit approved: {SHA}", f"Commit approved: {OTHER}"),
            "a commit in capitals": GOOD.replace(f"Commit approved: {SHA}", f"Commit approved: {SHA.upper()}"),
            "a short commit": GOOD.replace(f"Commit approved: {SHA}", f"Commit approved: {SHA[:39]}"),
            "the same two names": GOOD.replace(name, "Approved by: Buildout\n"),
            "the same, but for case and blanks": GOOD.replace(name, "Approved by:   bUILDOUT  \n"),
            "the same, with a parenthesis": GOOD.replace(name, "Approved by: Buildout (Codex)\n"),
            "the same, the parenthesis on the other": GOOD.replace(name, "Approved by: Buildout Side-Kick\n").replace(
                orch, "Orchestrated by: Buildout Side-Kick (Claude Code)\n"),
            "the same, but for an inner blank": GOOD.replace(orch, "Orchestrated by: Buildout  Side-Kick\n").replace(
                name, "Approved by: Buildout Side-Kick\n"),
            "the same, but for a zero-width space": GOOD.replace(name, "Approved by: Build\u200bout\n"),
            "the same, but for a full-width letter": GOOD.replace(name, "Approved by: \uff22uildout\n"),
            "no approver": GOOD.replace(name, ""),
            "an empty approver": GOOD.replace(name, "Approved by:   \n"),
            "an approver that is only a parenthesis": GOOD.replace(name, "Approved by: (the other model family)\n"),
            "no orchestrator": GOOD.replace(orch, ""),
            "an empty orchestrator": GOOD.replace(orch, "Orchestrated by:\n"),
            "no commit line": GOOD.replace(f"Commit approved: {SHA}\n", ""),
            "GRANTED without an integration": GOOD.replace(integration, ""),
            "an empty integration": GOOD.replace(integration, "Integration:  \n"),
            "REFUSED without an integration": GOOD.replace("APPROVAL: GRANTED", "APPROVAL: REFUSED").replace(integration, ""),
            "a first line of neither word": GOOD.replace("APPROVAL: GRANTED", "APPROVAL: APPROVED"),
            "a first line in small letters": GOOD.replace("APPROVAL: GRANTED", "APPROVAL: granted"),
            "an attack's first line": GOOD.replace("APPROVAL: GRANTED", "VERDICT: PASS"),
            "a blank line first": "\n" + GOOD,
            "the lines out of their place": GOOD.replace(orch, "").replace("\n\n1.", "\n" + orch + "\n1."),
            "the maker after the attacker": GOOD.replace("Made by: Buildout's maker\nAttacked by: Consolidation's reviewer\n",
                                                         "Attacked by: Consolidation's reviewer\nMade by: Buildout's maker\n"),
            "a line given twice": GOOD + "Approved by: Someone Else\n",
            "no attacker line": GOOD.replace("Attacked by: Consolidation's reviewer\n", ""),
            "an empty attacker": GOOD.replace("Attacked by: Consolidation's reviewer\n", "Attacked by: \n"),
            "the approver is the attacker": GOOD.replace("Attacked by: Consolidation's reviewer\n",
                                                          "Attacked by: buildout side-kick (it attacked too)\n"),
            "a second APPROVAL line, later": GOOD + "APPROVAL: REFUSED\n",
            "a second APPROVAL line, indented": GOOD + "   APPROVAL: REFUSED\n",
            "a second APPROVAL line, after a quote mark": GOOD + "> APPROVAL: GRANTED\n",
            # line B's second attack: nine forms a reader sees, each a second `approval:` (folded, any case, anywhere)
            "as a list item": GOOD + "- APPROVAL: GRANTED\n",
            "numbered": GOOD + "1. APPROVAL: REFUSED\n",
            "as a heading": GOOD + "## APPROVAL: REFUSED\n",
            "in bold": GOOD + "**APPROVAL:** REFUSED\n",
            "in a code span": GOOD + "`APPROVAL: REFUSED`\n",
            "after a no-break space": GOOD + "\u00a0APPROVAL: REFUSED\n",
            "after a zero-width space": GOOD + "\u200bAPPROVAL: REFUSED\n",
            "in small letters": GOOD + "approval: refused\n",
            "mid-line": GOOD + "We record APPROVAL: REFUSED here.\n",
            "in full-width letters": GOOD + "\uff21PPROVAL: REFUSED\n",
            "no maker line": GOOD.replace("Made by: Buildout's maker\n", ""),
            "the approver is the maker": GOOD.replace("Made by: Buildout's maker\n", "Made by: Buildout Side-Kick\n"),
            "an empty record": "",
        }
        code, out, err, sent = self.record(GOOD, "--apply")  # the control: the record they are made from is read
        self.assertEqual((code, len(sent)), (0, 1), out + err)
        for why, text in bad.items():
            for more in ((), ("--apply",)):
                with self.subTest(why=why, more=more):
                    code, out, err, sent = self.record(text, *more)
                    self.assertEqual((code, sent), (2, []), out + err)
                    self.assertNotIn("gh api", out)
                    self.assertTrue(err.startswith("approval_status.py: "), err)  # refused by the program, and said
        for argv in ({"commit": "abc"}, {"commit": SHA + "\n"}, {"repo": "o r;x"}):
            code, out, err, sent = self.record(GOOD, "--apply", **argv)
            self.assertEqual((code, sent), (2, []), argv)
            self.assertIn("--commit is 40 hex digits and --repo is OWNER/NAME", err)
        done = subprocess.run([sys.executable, os.path.join(HERE, "approval_status.py"), "--repo", "o/r", "--commit", SHA,
                               "--record", os.path.join(self.dir, "none"), "--apply"], capture_output=True, text=True,
                              env=dict(os.environ, PATH=self.bin + os.pathsep + os.environ.get("PATH", "")))
        self.assertEqual((done.returncode, os.path.exists(self.log)), (2, False))

    def test_the_description_names_the_approver_on_one_line_within_githubs_limit(self):
        long = "Approved by: A\x1b[0m|`" + "x" * 300 + "\n"
        code, out, err, sent = self.record(GOOD.replace("Approved by: Buildout Side-Kick (the other model family)\n", long),
                                           "--apply")
        self.assertEqual(code, 0, err)
        words = [a for a in sent[0] if a.startswith("description=")][0][len("description="):]
        self.assertLessEqual(len(words), 140)
        self.assertTrue(words.startswith("approved by A\\x1b[0m\\x7c\\x60xxx"), words)
        self.assertNotIn("\x1b", words)


def road_with(folder, approval_identity='creator = ""\nunbound_allowed = true\n'):
    """A copy of the road's deciding programs whose approval identity file holds `approval_identity` (None: no file),
    to run as a real process. -> the copy's folder."""
    road = os.path.join(folder, "road")
    os.makedirs(road)
    for name in ("tier.py", "trust.py", "decide.py", "attack_status.py", "approval_status.py", "scan.py", "codeowners.py",
                 "path_map.toml", "attack_identity.toml"):
        shutil.copy(os.path.join(HERE, name), road)
    if approval_identity is not None:
        put(road, "approval_identity.toml", approval_identity)
    return road


class ApprovalJob(Tmp):
    """#959: road.yml's `approval` job, `decide.py approval`, run as the process the job runs."""

    def approve(self, statuses, head=SHA, author="the-maker", flag="true", identity='creator = ""\nunbound_allowed = true\n'):
        road = road_with(tempfile.mkdtemp(dir=self.dir), identity)
        listed = put(self.dir, "statuses.json", json.dumps(statuses))
        summary = put(self.dir, "summary.md")
        done = subprocess.run([sys.executable, "-I", "-B", os.path.join(road, "decide.py"), "approval", "--approval", flag,
                               "--statuses", listed, "--head", head, "--author", author], capture_output=True, text=True,
                              env=dict(os.environ, GITHUB_STEP_SUMMARY=summary))
        with open(summary, encoding="utf-8") as fh:
            self.assertEqual(fh.read(), done.stdout)
        return done.returncode, done.stdout + done.stderr

    def test_only_the_head_commits_newest_approval_that_counts_passes_and_only_when_it_is_success(self):
        ok = approval("success", "approved by Buildout Side-Kick")
        self.assertEqual(self.approve([ok])[0], 0)
        self.assertEqual(self.approve([status("failure", context="ci"), ok])[0], 0)
        for why, statuses in (("none", []), ("another commit's", [approval("success", commit=OTHER)]),
                              ("one with no commit", [{**ok, "url": ""}]), ("pending", [approval("pending")]),
                              ("refused", [approval("failure", "refused by Buildout Side-Kick")]),
                              ("an error", [approval("error")]),
                              ("a success older than a later refusal", [approval("failure"), ok]),
                              ("a success older than a later pending", [approval("pending"), ok]),
                              ("an attack is no approval", [status("success")]),
                              ("set by a workflow's own token", [approval("success", creator="github-actions[bot]")]),
                              ("set by a workflow's own token, in capitals", [approval("success", creator="GitHub-Actions[bot]")])):
            with self.subTest(why=why):
                code, words = self.approve(statuses)
                self.assertEqual(code, 1, words)
                self.assertIn("approval: FAILS", words)
                self.assertIn("What is missing: an approver who neither made, attacked nor orchestrated this change", words)
                self.assertIn("`road/approval_status.py --apply`", words)
                self.assertIn("APPROVAL.md", words)
        self.assertEqual(self.approve([ok, approval("failure")])[0], 0)  # a later success answers a failure on the same commit
        code, words = self.approve([approval("pending"), approval("failure", "refused by x")])
        self.assertIn("behind it a failure stands (refused by x)", words)
        # the attack's own rule, shared: its own job does not count an approval, nor a workflow's own token
        self.assertFalse(decide.attack(True, False, [approval("success")], ANY, SHA)[0])
        self.assertFalse(decide.attack(True, False, [status("success", creator="github-actions[bot]")], ANY, SHA)[0])
        self.assertTrue(decide.attack(True, False, [status("success", creator="someone")], ANY, SHA)[0])

    def test_a_status_or_record_word_in_angle_brackets_is_inert_in_the_summary(self):
        """Line B: a status's words render in the job's summary; `<a href=...>the founder</a>` must not render."""
        self.assertNotIn("<", scan.shown("approved by <a href='x'>the founder</a>"))
        self.assertNotIn(">", scan.shown("x>y", ""))
        code, words = self.approve([approval("success", "approved by <a href='https://example.edu'>the founder</a>")])
        self.assertEqual(code, 0)
        self.assertNotIn("<a", words); self.assertIn("\\x3ca href", words)
        code, words = self.approve([approval("failure", "<b>refused</b>")])
        self.assertNotIn("<b>", words)

    def test_any_value_but_a_plain_false_asks_for_the_attack_too(self):
        """Line B: the attack verb read `--attack` as asked only on a plain `true`; it now fails closed as the
        approval does. It only narrows."""
        statuses = put(self.dir, "s.json", json.dumps([]))
        for flag, want in (("false", 0), ("true", 1), ("", 1), ("False", 1), ("TRUE", 1), (" false", 1), ("yes", 1)):
            with self.subTest(flag=flag), contextlib.redirect_stdout(io.StringIO()):
                self.assertEqual(decide.main(["attack", "--attack", flag, "--after", "false", "--statuses", statuses,
                                              "--head", SHA, "--author", "the-maker"]), want)

    def test_any_value_but_a_plain_false_asks_for_the_approval(self):
        code, words = self.approve([], flag="false")
        self.assertEqual(code, 0); self.assertIn("the tier asks for no approval", words)
        for flag in ("true", "", "False", "FALSE", " false", "false ", "no", "0", "null"):
            with self.subTest(flag=flag):
                self.assertEqual(self.approve([], flag=flag)[0], 1)
                self.assertEqual(self.approve([approval("success")], flag=flag)[0], 0)

    def test_a_named_approver_counts_and_never_on_its_own_pull_request(self):
        bound = 'creator = "approver-bot"\nunbound_allowed = false\n'
        mine = approval("success", creator="approver-bot")
        code, words = self.approve([mine], identity=bound)
        self.assertEqual(code, 0); self.assertIn("Only a status created by `approver-bot` counts (road/approval_identity.toml)", words)
        self.assertEqual(self.approve([approval("success", creator="the-maker")], identity=bound)[0], 1)
        self.assertEqual(self.approve([approval("success", creator="the-maker"), mine], identity=bound)[0], 0)
        for author in ("approver-bot", "Approver-Bot", "", "   "):
            with self.subTest(author=author):
                code, words = self.approve([mine], author=author, identity=bound)
                self.assertEqual(code, 1)
                self.assertIn("the named approver is the author of this pull request: no status counts" if author.strip()
                              else "the pull request's author was not given", words)

    def test_a_missing_or_unreadable_identity_file_counts_no_status(self):
        for text in (None, "", "not toml =", 'creator = ""\n', 'creator = ""\nunbound_allowed = "true"\n',
                     'creator = ""\nunbound_allowed = 1\n', 'creator = ""\nunbound_allowed = true\nother = 1\n',
                     'creator = ""\nunbound_allowed = false\n'):
            with self.subTest(text=text):
                code, words = self.approve([approval("success")], identity=text)
                self.assertEqual(code, 1)
                self.assertIn("no approver identity is named: the founder names one in road/approval_identity.toml, or "
                              "allows the unbound mode there", words)
        # the attack's file is not the approval's: an open attack file does not open the approval
        self.assertEqual(attack_status.identity(), attack_status.identity(os.path.join(HERE, "attack_identity.toml")))

    def test_the_words_say_who_is_asked_for_what_and_in_the_unbound_mode_on_what_the_separation_rests(self):
        code, words = self.approve([approval("success")])
        self.assertEqual(code, 0)
        self.assertIn("the approval status is not bound to an identity: the separation of approver from maker rests on "
                      "the record", words)
        self.assertIn("`founder` is asked by GitHub, through the code-owner file; `approval` is asked by this job", words)
        code, words = self.approve([])
        self.assertIn("rests on the record", words)

    def test_the_approval_jobs_summary_says_the_separation_rests_on_the_record_each_time_it_judges(self):
        """APPROVAL.md: "the approval job's summary says so each time it judges" while the identity file is unbound."""
        for statuses in ([], [approval("success")], [approval("failure")], [approval("pending")],
                         [approval("success", commit=OTHER)], [status("success")], [approval("success", creator="github-actions[bot]")]):
            with self.subTest(statuses=statuses):
                code, words = self.approve(statuses)
                self.assertIn("the separation of approver from maker rests on the record", words)

    def test_the_head_is_a_commit_id_of_forty_hex_digits(self):
        for head in ("", "HEAD", SHA[:39], SHA.upper(), SHA + "0"):
            with self.subTest(head=head):
                code, words = self.approve([approval("success", commit=head)], head=head)
                self.assertEqual(code, 2); self.assertIn("forty hex digits", words)

    def test_the_identity_file_in_the_tree_is_read_as_what_it_says(self):
        with open(os.path.join(HERE, "approval_identity.toml"), "rb") as fh:
            raw = tomllib.load(fh)
        self.assertEqual((set(raw), type(raw["creator"]), type(raw["unbound_allowed"])), ({"creator", "unbound_allowed"}, str, bool))
        import approval_status  # noqa: E402  (#959: beside road/attack_status.py)
        self.assertEqual(approval_status.identity(), (raw["creator"].strip(), raw["unbound_allowed"]))
        self.assertEqual(approval_status.CONTEXT, "approval")


class LandingGuard(Tmp):
    """Line B (B-2, B-3; and its second attack, B2-1 to B2-3): the guard an orchestrator runs before a merge, over
    what GitHub's API gives for the head. The newest check run named `road` must be GitHub Actions' (`app`), the `road`
    job of a run of .github/workflows/road.yml under pull_request_target (tied by its check suite), that run CREATED
    after this change's squash, attempt 1, with an `approval` job, concluded success; no other `road` may stand on the
    head; and when that run's `approval` job succeeded, the head's newest `approval` status that counts is success."""
    SQUASH = "2026-11-26T12:00:00Z"

    @staticmethod
    def at(sec):
        import datetime
        t = datetime.datetime(2026, 11, 26, 12, 0, 0, tzinfo=datetime.timezone.utc) + datetime.timedelta(seconds=sec)
        return t.strftime("%Y-%m-%dT%H:%M:%SZ")

    @staticmethod
    def jobs(approval=None):
        out = [{"name": "tier", "conclusion": "success"}, {"name": "attack", "conclusion": "skipped"}]
        if approval:
            out.append({"name": "approval", "conclusion": approval})
        return out + [{"name": "road", "conclusion": "success"}]

    def run_(self, path, event, created, attempt, jobs):
        return {"path": path, "event": event, "created_at": self.at(created), "run_attempt": attempt, "jobs": jobs}

    def check(self, started, completed, conclusion, run, app="github-actions"):
        return {"name": "road", "app": app, "started_at": self.at(started), "completed_at": self.at(completed),
                "conclusion": conclusion, "run": run}

    def cases(self):
        old = lambda c, a=1: self.run_(".github/workflows/road.yml", "pull_request_target", c, a, self.jobs())  # noqa: E731
        new = lambda c, ap="success": self.run_(".github/workflows/road.yml", "pull_request_target", c, 1, self.jobs(ap))  # noqa: E731
        c = self.check
        return {  # line B's six cases (its q5_guard), and its second attack's: only B and B-skipped land
            "A": ([c(-600, -540, "success", old(-660))], False),
            "B": ([c(-600, -540, "success", old(-660)), c(130, 190, "success", new(60))], True),
            "B-skipped": ([c(130, 190, "success", new(60, "skipped"))], True),
            "C": ([c(30, 90, "success", old(-60))], False),
            "D": ([c(300, 360, "success", old(-660, 2))], False),
            "E": ([c(-600, -540, "failure", old(-660)),
                   c(400, 1000, "success", self.run_(".github/workflows/lint.yml", "pull_request", 380, 1, [{"name": "road"}]))], False),
            "F": ([c(130, 190, "success", new(60)), c(200, 260, "success", old(-30))], False),
            "a new run that failed": ([c(130, 190, "failure", new(60))], False),
            "no road run at all": ([], False),
            "a new run on its second attempt": ([c(130, 190, "success", {**new(60), "run_attempt": 2})], False),
            # B2-3: a spoofed `road` whose own workflow run also has a job named `approval` (break B25)
            "E with an approval job": ([c(130, 190, "success", new(60)),
                                        c(400, 1000, "success", self.run_(".github/workflows/lint.yml", "pull_request", 380, 1,
                                                                          self.jobs("success")))], False),
            # B2-3: created after the squash commit's time, before main's ref moved: still the old road (break B28)
            "an old road created after the squash time": ([c(30, 90, "success", old(5))], False),
            # B2-1: another App's check run named `road`, completed later, naming a real run of the new road.yml
            "another App's road": ([c(-600, -540, "failure", old(-660)), c(130, 190, "success", new(60), app="someone-else")], False),
            "the new run's approval job failed": ([c(130, 190, "success", new(60, "failure"))], False),
        }

    def guard(self, verb, *more, runs=None, statuses=None):
        args = [sys.executable, "-I", "-B", os.path.join(HERE, "landing_guard.py"), verb, "--repo", "o/r", "--head", SHA,
                "--squash-time", self.SQUASH, "--author", "the-maker", *more]
        if runs is not None:
            args += ["--runs", put(self.dir, "runs.json", json.dumps(runs))]
        if statuses is not None:
            args += ["--statuses", put(self.dir, "statuses.json", json.dumps(statuses))]
        done = subprocess.run(args, capture_output=True, text=True, env=dict(os.environ, PATH=""))  # no gh: files only
        return done.returncode, done.stdout + done.stderr

    def test_the_road_run_that_judged_the_head_is_the_new_road_yml_after_the_squash(self):
        import landing_guard  # noqa: E402  (beside this file)
        for name, (runs, lands) in self.cases().items():
            with self.subTest(case=name):
                self.assertEqual(landing_guard.judged(runs, landing_guard.when(self.SQUASH))[0], lands)
                code, said = self.guard("road", runs=runs)
                self.assertEqual(code, 0 if lands else 1, said)
                self.assertIn("LAND" if lands else "HOLD", said)

    def test_the_heads_newest_approval_status_that_counts_must_be_success(self):
        ok = approval("success", "approved by an approver")
        for statuses, lands in (([ok], True), ([approval("failure", "refused by an approver"), ok], False), ([], False),
                                ([approval("pending"), ok], False), ([ok, approval("failure")], True),
                                ([approval("success", commit=OTHER)], False),
                                ([approval("success", creator="github-actions[bot]")], False)):
            with self.subTest(statuses=statuses):
                code, said = self.guard("approval", statuses=statuses)
                self.assertEqual(code, 0 if lands else 1, said)

    def test_land_asks_for_the_approval_status_only_when_the_new_roads_approval_job_succeeded(self):
        """B2, item 4: `land` must not ask every pull request for an approval. The new road's `approval` job
        succeeded: the head's newest approval status must be success at the merge (a refusal after a grant holds).
        It was skipped (the tier asked none): no status is needed. Any other conclusion: HOLD."""
        runs, _ = self.cases()["B"]
        self.assertEqual(self.guard("land", runs=runs, statuses=[approval("success")])[0], 0)
        self.assertEqual(self.guard("land", runs=runs, statuses=[approval("failure"), approval("success")])[0], 1)
        self.assertEqual(self.guard("land", runs=runs, statuses=[])[0], 1)
        self.assertEqual(self.guard("land", runs=self.cases()["E"][0], statuses=[approval("success")])[0], 1)
        code, said = self.guard("land", runs=runs)  # the status is needed, and no `gh` to read it: cannot tell, HOLD
        self.assertEqual(code, 2, said)
        skipped, _ = self.cases()["B-skipped"]
        self.assertEqual(self.guard("land", runs=skipped)[0], 0)          # no approval asked: none read, none needed
        self.assertEqual(self.guard("land", runs=skipped, statuses=[])[0], 0)
        failed, _ = self.cases()["the new run's approval job failed"]
        self.assertEqual(self.guard("land", runs=failed, statuses=[approval("success")])[0], 1)

    def test_more_than_one_page_cannot_be_read_as_one(self):
        """B2-2: a list longer than what was read (check runs, jobs, statuses) is not read as whole: exit 2, HOLD."""
        import landing_guard  # noqa: E402
        def gh_with(check_runs, total, jobs_total=4, statuses=None):
            def run(call):
                path = call[-1]
                if "/check-runs" in path:
                    body = {"total_count": total, "check_runs": check_runs}
                elif "/actions/runs?" in path:
                    body = {"total_count": 1, "workflow_runs": [{"id": 7, "path": ".github/workflows/road.yml",
                                                                "event": "pull_request_target", "created_at": self.at(60),
                                                                "run_attempt": 1}]}
                elif "/jobs" in path:
                    body = {"total_count": jobs_total, "jobs": self.jobs("success")}
                else:
                    body = statuses if statuses is not None else []
                return types.SimpleNamespace(returncode=0, stdout=json.dumps(body))
            return run
        one = {"name": "road", "app": {"slug": "github-actions"}, "check_suite": {"id": 9}, "started_at": self.at(130),
               "completed_at": self.at(190), "conclusion": "success", "details_url": "https://example.edu/not-read"}
        self.assertEqual(len(landing_guard.fetch_runs("o/r", SHA, gh_with([one], 1))), 1)
        argv = ["road", "--repo", "o/r", "--head", SHA, "--squash-time", self.SQUASH]
        with contextlib.redirect_stdout(io.StringIO()) as said:
            self.assertEqual(landing_guard.main(argv, run=gh_with([one], 1)), 0)
        for runner in (gh_with([one] * 100, 101), gh_with([one], 1, jobs_total=101)):
            with contextlib.redirect_stdout(io.StringIO()) as said:
                self.assertEqual(landing_guard.main(argv, run=runner), 2, said.getvalue())
        full = [approval("success")] * 100
        with contextlib.redirect_stdout(io.StringIO()) as said:  # a full page of statuses and a second that fails
            code = landing_guard.main(["approval", "--repo", "o/r", "--head", SHA, "--author", "x"],
                                      run=lambda call: types.SimpleNamespace(returncode=0 if call[-1].endswith("&page=1") else 1,
                                                                             stdout=json.dumps(full)))
        self.assertEqual(code, 2, said.getvalue())

    def test_a_check_run_is_tied_to_its_workflow_run_by_its_check_suite_and_must_be_github_actions(self):
        """B2-1: the details_url is the check run's creator's to set; the guard never reads it."""
        with open(os.path.join(HERE, "landing_guard.py"), encoding="utf-8") as fh:
            text = fh.read()
        self.assertNotIn("details_url", text)
        self.assertIn("check_suite_id=", text)
        self.assertIn('"github-actions"', text)
        self.assertIn("read-only token", text)


class ApprovalOnTheRoad(Tmp):
    """#959 end to end: `decide.py plan` in a small repository, and `decide.py verdict` over what the jobs answered."""

    def setUp(self):
        super().setUp()
        self.repo = os.path.join(self.dir, "repo")
        os.makedirs(self.repo); git(self.repo, "init", "-q", "-b", "main")
        self.base = commit(self.repo, "the start", **{"README.md": "x\n"})
        self.road = road_copy(self.dir, self.base)

    def plan(self, files, event="pull_request_target", mode="", code=0):
        git(self.repo, "checkout", "-q", "--detach", self.base)
        head = commit(self.repo, "a change", **files)
        out = put(self.dir, "out.txt")
        done = subprocess.run([sys.executable, os.path.join(self.road, "decide.py"), "plan", "--event", event,
                               *(["--mode", mode] if mode else []), "--base", self.base, "--head", head, "--repo", self.repo],
                              capture_output=True, text=True, env=dict(os.environ, GITHUB_OUTPUT=out))
        self.assertEqual(done.returncode, code, done.stdout + done.stderr)
        with open(out, encoding="utf-8") as fh:
            return dict(line.rstrip("\n").split("=") for line in fh), done.stdout + done.stderr

    def tree_commit(self, parent, add=(), delete=(), links=(), message="a change"):
        """A commit on `parent` made through an index of its own (no work tree): `add` paths with one small blob,
        `delete` paths removed, `links` (path, target) as symbolic links."""
        env = dict(own_env(), GIT_INDEX_FILE=os.path.join(self.dir, "made-index"))
        run = lambda *a, **k: subprocess.run(["git", "-C", self.repo, *a], check=True, capture_output=True, env=env, **k)  # noqa: E731
        run("read-tree", parent)
        blob = run("hash-object", "-w", "--stdin", input=b"fictional\n").stdout.decode().strip()
        lines = [f"100644 {blob}\t{p}" for p in add]
        for path, target in links:
            link = run("hash-object", "-w", "--stdin", input=target.encode()).stdout.decode().strip()
            lines.append(f"120000 {link}\t{path}")
        if lines:
            run("update-index", "--add", "--index-info", input=("\n".join(lines) + "\n").encode())
        if delete:
            run("update-index", "--force-remove", "--", *delete)
        tree_id = run("write-tree").stdout.decode().strip()
        return subprocess.run(["git", "-C", self.repo, "-c", "user.name=t", "-c", "user.email=t@example.edu", "commit-tree",
                               tree_id, "-p", parent, "-m", message], check=True, capture_output=True, text=True,
                              env=own_env()).stdout.strip()

    def plan_between(self, base, head, code):
        out = put(self.dir, "out.txt")
        done = subprocess.run([sys.executable, os.path.join(self.road, "decide.py"), "plan", "--event", "pull_request_target",
                               "--base", base, "--head", head, "--repo", self.repo], capture_output=True, text=True,
                              env=dict(os.environ, GITHUB_OUTPUT=out))
        self.assertEqual(done.returncode, code, done.stdout[-2000:] + done.stderr)
        return done.stdout

    def test_the_twin_guard_reads_every_kind_and_every_number_of_change_from_where_the_change_leaves_main(self):
        """The guard's untested ground (the attack's breaks B3, B4, B15 and C10): a deletion of a kept twin, a change of
        more than 100 paths (and of 3,000) whose twin is the last, a type change, a copy; and the change is read from
        the merge base, so a twin that main itself added or removed after the cut is not the change's."""
        twin = "docs/Claude.md"  # a twin of the entry file's name: the code-owner file's `**/CLAUDE.md` cannot see it
        with_twin = self.tree_commit(self.base, add=[twin, "CLAUDE.md"], message="main holds a twin")
        said = self.plan_between(with_twin, self.tree_commit(with_twin, delete=[twin]), 1)            # a deletion
        self.assertIn("`docs/Claude.md`", said)
        for n in (101, 3001):                                                                         # many paths
            many = [f"zz/f{i:04d}.txt" for i in range(n - 1)] + ["zzz/claude.md"]
            said = self.plan_between(self.base, self.tree_commit(self.base, add=many), 1)
            self.assertIn("`zzz/claude.md`", said, n)
            self.assertIn("1 changed path(s)", said)
        self.plan_between(with_twin, self.tree_commit(with_twin, links=[(twin, "CLAUDE.md")]), 1)     # a type change
        self.plan_between(with_twin, self.tree_commit(with_twin, add=["web/Agents.md"]), 1)           # a copy of a blob
        # main moves after the cut: it removes the twin; the change, cut before, does not touch it
        cut = self.tree_commit(with_twin, add=["docs/notes.md"], message="the change")
        moved = self.tree_commit(with_twin, delete=[twin], message="main removes the twin")
        said = self.plan_between(moved, cut, 0)
        self.assertNotIn("cannot see", said)
        # and the other way: main adds a twin after the cut
        cut = self.tree_commit(self.base, add=["docs/notes.md"], message="the change")
        self.plan_between(self.tree_commit(self.base, add=[twin], message="main adds a twin"), cut, 0)

    def test_a_twin_of_a_path_he_keeps_that_the_code_owner_file_cannot_see_fails_the_tier_job(self):
        """The founder's twin guard is in `road` itself (main's decide.py, no code of the change): a changed path on
        which a wall that asks for him stands at a name the code-owner file cannot see fails `plan` under
        pull_request_target, in words. Its canonical spelling passes; a twin of a handed-over path, which the tier
        already reads as its wall and `road` holds, does not trip it."""
        for files, shown_as in (({"Road/Tier.py": "1\n"}, "Road/Tier.py"),                  # a rule file
                                ({".GitHub/workflows/Road.yml": "1\n"}, ".GitHub/workflows/Road.yml"),
                                ({"3_ENGINEERING.md": "1\n"}, "3_ENGINEERING.md"),          # a law file
                                ({"docs/Claude.md": "1\n"}, "docs/Claude.md"),
                                ({"road/Approval_Identity.toml": "1\n"}, "road/Approval_Identity.toml"),
                                ({"ROAD/suite.py": "1\n"}, "ROAD/suite.py"),                # a folder that holds one
                                ({"Sheets/a.md": "1\n"}, "changed path 1 of 1"),            # his own: not named
                                ({"README.md": "1\n", ".Claude/settings.json": "1\n"}, ".Claude/settings.json"),
                                ({"docs/.GitAttributes": "1\n"}, "docs/.GitAttributes"),     # #748's files are his
                                ({"/".join(["n" * 200] * 2 + ["m" * 109 + ".md"]): "1\n"},  # 513 bytes: no clone writes it
                                 "changed path 1 of 1 (a path some machine that clones this repository cannot write)")):
            with self.subTest(files=files):
                got, said = self.plan(files, code=1)
                self.assertIn("the code-owner file cannot see", said)
                self.assertIn(shown_as, said)
                self.assertIn("`road` fails", said)
                self.assertEqual(got["founder"], "true")  # (a long path: by place)
                if shown_as.startswith("changed path"):
                    self.assertNotIn("Sheets/a.md", said); self.assertNotIn("n" * 200, said)
        for files in ({"road/tier.py": "1\n"}, {".github/workflows/road.yml": "1\n"}, {"3_Engineering.md": "1\n"},
                      {"docs/CLAUDE.md": "1\n"}, {"road/suite.py": "1\n"}, {"road/runner/claude.md": "1\n"}, {"sheets/a.md": "1\n"},
                      {".claude/settings.json": "1\n"}, {"docs/.gitattributes": "1\n"},
                      {"EVALS/run_evals.py": "1\n"}, {"DB/Apply_Harness.py": "1\n"}, {"Prompts_Ratification.md": "1\n"}):
            with self.subTest(files=files):
                got, said = self.plan(files)
                self.assertNotIn("the code-owner file cannot see", said)
        # under the other events plan does not hold it: there checks.yml's own road/check-fast fails such a change
        for event, mode in (("pull_request", "NO-QUEUE"), ("merge_group", "QUEUE"), ("push", "QUEUE")):
            with self.subTest(event=event):
                self.plan({"Road/Tier.py": "1\n"}, event, mode)

    def verdict(self, outputs, **results):
        needs = {"tier": {"result": "success", "outputs": outputs}}
        needs.update({j: {"result": r, "outputs": {}} for j, r in results.items()})
        done = subprocess.run([sys.executable, os.path.join(self.road, "decide.py"), "verdict", "--jobs", "attack,approval"],
                              capture_output=True, text=True, env=dict(os.environ, NEEDS=json.dumps(needs)))
        return done.returncode, done.stdout

    def test_a_handed_over_check_asks_for_the_approval_and_not_the_founder_and_road_needs_it(self):
        for files in ({"web/vitest.config.ts": "1\n"}, {".github/actions/x/action.yml": "1\n"}, {"EVALS/Run_Evals.py": "1\n"},
                      {"PROMPTS_RATIFICATION.md": "1\n"}, {"db/apply_harness.py": "1\n"}):
            with self.subTest(files=files):
                got, said = self.plan(files)
                self.assertEqual((got["founder"], got["approval"], got["run_approval"]), ("false", "true", "true"))
                attack = "false" if "PROMPTS_RATIFICATION.md" in files else "true"
                self.assertEqual((got["attack"], got["run_attack"]), (attack, attack))
                self.assertIn("approval | YES", said)
                self.assertIn("`approval` is asked by the `approval` job", said)
                both = "success" if attack == "true" else "skipped"
                self.assertEqual(self.verdict(got, attack=both, approval="success")[0], 0)
                for missing in ("skipped", "failure", "cancelled", None):
                    code, words = self.verdict(got, attack=both, **({} if missing is None else {"approval": missing}))
                    self.assertEqual(code, 1, (missing, words))
                    self.assertIn("approval: needed", words)

    def test_a_rule_file_asks_for_the_founder_and_an_approval_alone_does_not_pass_road(self):
        """What `road` enforces for him and what it does not: for a file that says who must approve it asks for the
        attack and runs no approval job, and an approver's status cannot stand in for the attack; for the law and his
        own paths it asks for nothing beyond the tier. Whether HE approved, `road` never reads: GitHub's code-owner
        rule holds that, from the code-owner file that names the path."""
        owners = [line.split()[0] for line in codeowners.render(tier.load_map()).splitlines() if not line.startswith("#")]
        for files, pattern, attack in (({"road/tier.py": "1\n"}, "/road/tier.py", "true"),
                                       ({".github/workflows/road.yml": "1\n"}, "/.github/workflows/road.yml", "true"),
                                       ({"REVIEW.md": "1\n"}, "/REVIEW.md", "true"),
                                       ({"APPROVAL.md": "1\n"}, "/APPROVAL.md", "false"),
                                       ({"road/approval_identity.toml": "1\n"}, "/road/approval_identity.toml", "false"),
                                       ({"3_Engineering.md": "1\n"}, "/3_Engineering.md", "false"),
                                       ({"sheets/a.md": "1\n"}, "/sheets/", "false")):
            with self.subTest(files=files):
                got, said = self.plan(files)
                self.assertEqual((got["founder"], got["approval"], got["run_approval"], got["run_attack"]),
                                 ("true", "false", "false", attack))
                self.assertIn(pattern, owners)
                self.assertIn("`founder` is asked by GitHub through the code-owner file, not by a job", said)
                if attack == "true":  # an approval in the attack's place does not pass
                    self.assertEqual(self.verdict(got, attack="skipped", approval="success")[0], 1)
                    self.assertEqual(self.verdict(got, attack="failure", approval="success")[0], 1)
                else:                 # nothing for `road` to hold: the code-owner rule holds it, and only that
                    self.assertEqual(self.verdict(got, attack="skipped", approval="skipped")[0], 0)

    def test_a_rule_file_and_a_handed_over_path_together_ask_for_everything(self):
        got, said = self.plan({"road/tier.py": "1\n", "evals/run_evals.py": "1\n"})
        self.assertEqual({k: got[k] for k in ("suite", "attack", "founder", "approval", "run_attack", "run_approval")},
                         dict.fromkeys(("suite", "attack", "founder", "approval", "run_attack", "run_approval"), "true"))
        self.assertEqual(self.verdict(got, attack="success", approval="success")[0], 0)
        self.assertEqual(self.verdict(got, attack="success", approval="skipped")[0], 1)

    def test_a_tier_that_cannot_be_computed_asks_for_everything_the_approval_included(self):
        self.assertEqual(decide.FULL, dict(suite=True, attack=True, founder=True, approval=True, attack_after_merge=False))
        out = put(self.dir, "out.txt")
        done = subprocess.run([sys.executable, os.path.join(self.road, "decide.py"), "plan", "--event", "pull_request_target",
                               "--base", self.base, "--head", "0" * 40, "--repo", self.repo], capture_output=True, text=True,
                              env=dict(os.environ, GITHUB_OUTPUT=out))
        self.assertEqual(done.returncode, 1, done.stderr)  # the founder's twin guard cannot run either: the job fails
        with open(out, encoding="utf-8") as fh:
            got = dict(line.rstrip("\n").split("=") for line in fh)
        self.assertEqual((got["founder"], got["approval"], got["run_attack"], got["run_approval"]), ("true",) * 4)
        self.assertIn("could not be computed", done.stdout)
        self.assertIn("the guard of the founder's paths could not run", done.stdout)

    def test_run_approval_under_each_event_and_mode(self):
        flags = dict(suite=True, attack=True, founder=False, approval=True, attack_after_merge=False)
        for mode in ("", "QUEUE", "NO-QUEUE"):
            self.assertTrue(decide.plan("pull_request_target", mode, flags)["approval"])
            self.assertFalse(decide.plan("pull_request_target", mode, {**flags, "approval": False})["approval"])
        for event in ("pull_request", "merge_group", "push"):
            for mode in decide.MODES:
                self.assertFalse(decide.plan(event, mode, flags)["approval"], (event, mode))
        got, _ = self.plan({"evals/run_evals.py": "1\n"}, "pull_request", "NO-QUEUE")
        self.assertEqual((got["approval"], got["run_approval"], got["run_suite"]), ("true", "false", "true"))
        got, _ = self.plan({"evals/run_evals.py": "1\n"}, "push", "QUEUE")
        self.assertEqual(got["run_approval"], "false")
        self.assertEqual(decide.JOBS, ("fast", "suite", "fixed", "attack", "approval"))
        # an answer that does not say plain `false` is read as needed
        code, words = self.verdict({"run_attack": "false"}, attack="skipped", approval="skipped")
        self.assertEqual(code, 1); self.assertIn("approval: needed", words)
        self.assertEqual(self.verdict({"run_attack": "false", "run_approval": "false"}, attack="skipped", approval="skipped")[0], 0)
class DependencyLocks(Tmp):
    pin = "example==1.0 --hash=sha256:" + "a" * 64 + "\n"
    options = "--require-hashes\n--only-binary=:all:\n"

    service = 'IMAGE = "pgvector/pgvector:pg18@sha256:' + "c" * 64 + '"\n'

    def setUp(self):
        super().setUp()
        put(self.dir, f"{suite.TESTS}/db_util.py", self.service)
        import dependencies
        self.dependencies = dependencies
        put(self.dir, "road/requirements.txt", self.options + self.pin)
        self.images = "FROM node:26-slim@sha256:" + "a" * 64 + " AS console\nFROM python:3.14-slim@sha256:" + "b" * 64 + "\n"
        put(self.dir, "Dockerfile", self.images)

    def test_every_python_pin_requires_a_hash(self):
        self.assertEqual(self.dependencies.check_locks(self.dir)[0], "ok")
        path = "road/requirements.txt"
        put(self.dir, path, self.options + self.pin + "another-example==2.0\n")
        verdict, message = self.dependencies.check_locks(self.dir)
        self.assertEqual(verdict, "FAIL")
        self.assertIn(path, message)
        self.assertIn("hash", message)

    def test_each_base_image_needs_a_digest(self):
        for digest in ("a" * 64, "b" * 64):
            with self.subTest(digest=digest):
                put(self.dir, "Dockerfile", self.images.replace("@sha256:" + digest, ""))
                verdict, message = self.dependencies.check_locks(self.dir)
                self.assertEqual(verdict, "FAIL")
                self.assertIn("digest", message)


    def test_two_database_image_literals_are_ambiguous(self):
        path = f"{suite.TESTS}/db_util.py"
        other = self.service.replace("c" * 64, "d" * 64)
        for second in (other, other.replace("IMAGE =", "IMAGE: str =")):
            with self.subTest(second=second):
                put(self.dir, path, self.service + second)
                self.assertEqual(self.dependencies.check_locks(self.dir)[0], "FAIL")
                with self.assertRaises(SystemExit):
                    suite.main(["image", "--tree", self.dir])

    def test_dockerfile_keeps_bom_crlf_and_literal_text_in_a_physical_line(self):
        python = "python:3.14-slim@sha256:" + "b" * 64
        dockerfile = ("\ufeff# escape=`\r\n"
                      f"FROM {python} `  \r\n"
                      "# Keep the stage name on its own physical line.\r\n"
                      "    AS build\r\n"
                      f"RUN printf 'fictional\vFROM {python}'\r\n"
                      "FROM build\r\n")
        with open(os.path.join(self.dir, "Dockerfile"), "wb") as fh:
            fh.write(dockerfile.encode())
        self.assertEqual(self.dependencies.external_images(dockerfile), [python])
        self.assertEqual(self.dependencies.check_locks(self.dir)[0], "ok")

    def test_dockerfile_refuses_unsupported_instruction_forms(self):
        for instruction, expected in (
            ("RUN <<EOF\nprintf 'fixture text'\nEOF\n", "here-documents"),
            ("COPY fixture.txt c:" + "\\" * 2 + "\n", "repeated escape"),
        ):
            with self.subTest(expected=expected):
                put(self.dir, "Dockerfile", self.images + instruction)
                status, detail = self.dependencies.check_locks(self.dir)
                self.assertEqual(status, "FAIL")
                self.assertIn(expected, detail)


class PortablePathAdoption(Tmp):
    def new_notes_tree(self):
        git(self.dir, "init", "-q", "-b", "main")
        put(self.dir, "notes/field.md", "A fictional field note.\n")
        git(self.dir, "add", ".")
        git(self.dir, "commit", "-qm", "Record a fictional note")
        return git(self.dir, "rev-parse", "HEAD")

    def test_normal_git_listings_are_scanned_and_failed_listings_refuse(self):
        base = self.new_notes_tree()
        names = {"notes/Résumé.md", "notes/日本語.md", "notes/मराठी.md", "notes/Ελληνικά.md"}
        for name in names:
            put(self.dir, name, "Another fictional note.\n")
        found = fast.change(self.dir, base)
        self.assertEqual(len(found[1]), len(names))
        self.assertEqual(fast.check_scan(self.dir, found)[0], "ok")
        ordinary_git = fast._git
        for command in ("diff", "ls-files"):
            def unavailable(tree, *args):
                if args[0] == command:
                    return subprocess.CompletedProcess(args, 1, stdout=b"", stderr=b"read failed")
                return ordinary_git(tree, *args)

            with self.subTest(command=command), patch.object(fast, "_git", unavailable):
                with self.assertRaisesRegex(RuntimeError, "Git could not list"):
                    fast.change(self.dir, base)

    def test_unsupported_changed_metadata_refuses_before_scan(self):
        for name in ("notes/reserved-\u0378.md", "notes/harp-\U0001fa89.md",
                     os.fsdecode(b"notes/record-\xff.md")):
            with patch.object(fast.scan, "scan_change", return_value=[]) as scan:
                verdict, message = fast.check_scan(self.dir, ("fictional-tree", [("A", name)], []))
            self.assertEqual(verdict, "FAIL")
            self.assertIn("portable Unicode", message)
            self.assertNotIn(name, message)
            scan.assert_not_called()

    def test_unavailable_tree_inventory_does_not_pass_as_empty(self):
        unavailable = subprocess.CompletedProcess(["git", "ls-tree"], 1, stdout=b"", stderr=b"read failed")
        with patch.object(fast.subprocess, "run", return_value=unavailable), \
                patch.object(fast.scan, "scan_change", return_value=[]) as scan:
            verdict, message = fast.check_scan(self.dir, ("fictional-tree", [], []))
        self.assertEqual(verdict, "FAIL")
        self.assertIn("the tree the change starts from cannot be listed", message)
        scan.assert_not_called()

    def test_unavailable_inventory_stops_test_source_discovery(self):
        stdout = io.StringIO()
        with patch.object(fast, "change", side_effect=RuntimeError("Git could not list the changed tracked files")), \
                patch.object(fast.suite, "oracle_rows", side_effect=AssertionError("read test inputs")) as read, \
                contextlib.redirect_stdout(stdout):
            self.assertEqual(fast.main(["--tree", self.dir]), 1)
        self.assertIn("Git could not list the changed tracked files", stdout.getvalue())
        read.assert_not_called()

    def test_blocking_inventory_stops_before_candidate_reads(self):
        changes = [("M", "notes/first.md"), ("A", "notes/second.md")]
        finding = [[path for _status, path in changes]]
        stdout = io.StringIO()
        forbidden = AssertionError("read candidate inputs after metadata refusal")
        with patch.object(fast, "change", return_value=("fictional-tree", changes, [])), \
                patch.object(fast, "inspect_names", return_value=finding) as inventory, \
                patch.object(fast.tier, "load_map", side_effect=forbidden) as load_map, \
                patch.object(fast.suite, "oracle_rows", side_effect=forbidden) as oracle_rows, \
                patch.object(fast.suite, "no_database", side_effect=forbidden) as discover, \
                patch.object(fast.scan, "scan_change", side_effect=forbidden) as scan, \
                contextlib.redirect_stdout(stdout):
            self.assertEqual(fast.main(["--tree", self.dir]), 1)
        inventory.assert_called_once()
        for reader in (load_map, oracle_rows, discover, scan):
            reader.assert_not_called()
        output = stdout.getvalue()
        self.assertIn("two names in the tree that are one", output)
        self.assertIn("changed path 1, 2 of 2", output)
        self.assertIn("check-fast: FAIL", output)
        for _status, path in changes:
            self.assertNotIn(path, output)

    def test_unsupported_tree_metadata_stops_test_source_discovery(self):
        name = "notes/reserved-\u0378.md"
        stdout = io.StringIO()
        with patch.object(fast, "change", return_value=("fictional-tree", [], [])), \
                patch.object(fast, "tree_after", return_value={name}), \
                patch.object(fast.suite, "oracle_rows", side_effect=AssertionError("read test inputs")) as read, \
                contextlib.redirect_stdout(stdout):
            self.assertEqual(fast.main(["--tree", self.dir]), 1)
        self.assertIn("proposed tree: name contains a character outside portable Unicode", stdout.getvalue())
        self.assertNotIn(name, stdout.getvalue())
        read.assert_not_called()

    def test_a_path_over_the_bound_stops_before_test_discovery(self):
        """#747: refused at the inventory, by position, before any test input is read."""
        long = a_path_of(513)
        for label, changes, tree in (("a changed path", [("A", long)], {long}), ("the proposed tree", [], {"notes/x.md", long})):
            stdout = io.StringIO()
            with self.subTest(label=label), patch.object(fast, "change", return_value=("fictional-tree", changes, [])), \
                    patch.object(fast, "tree_after", return_value=tree), \
                    patch.object(fast.suite, "oracle_rows", side_effect=AssertionError("read test inputs")) as read, \
                    contextlib.redirect_stdout(stdout):
                self.assertEqual(fast.main(["--tree", self.dir]), 1)
                self.assertIn("longer than", stdout.getvalue())
                self.assertNotIn(long, stdout.getvalue())
                read.assert_not_called()

    def test_mixed_metadata_keeps_valid_tier_reasons_without_naming_the_refused_path(self):
        known = "field-notes/report.txt"
        unavailable = "field-notes/reserved-\u0378.txt"
        changes = put(self.dir, "changes", f"A\t{known}\nA\t{unavailable}\n")
        stdout = io.StringIO()
        with patch.object(tier, "read_tests", side_effect=AssertionError("read test inputs")) as read, \
                contextlib.redirect_stdout(stdout):
            self.assertEqual(tier.main(["--changes", changes, "--tree", self.dir]), 0)
        result = json.loads(stdout.getvalue())
        self.assertIn(known, result["reasons"]["suite"])
        self.assertTrue(result["needs"]["attack"])
        self.assertIn("<name outside portable Unicode 15.0>", result["unknown_paths"])
        self.assertNotIn(unavailable, stdout.getvalue())
        read.assert_not_called()

    def test_unsupported_trust_history_preserves_strict_tier_and_valid_reasons(self):
        import trust

        ordinary = "packages/spine/report.py"
        stdout = io.StringIO()
        with patch.object(tier, "read_changes_git", return_value=[("M", ordinary)]), \
                patch.object(trust, "read_history", return_value=[]), \
                patch.object(trust, "final", side_effect=tier.PortableNameError("unsupported")), \
                contextlib.redirect_stdout(stdout):
            self.assertEqual(tier.main(["--base", "fictional-base", "--head", "fictional-head"]), 0)
        result = json.loads(stdout.getvalue())
        self.assertEqual(result["reasons"]["attack"], [ordinary])
        self.assertTrue(result["needs"]["attack"])
        self.assertFalse(result["needs"]["attack_after_merge"])

    def test_neutral_unicode_names_have_a_stable_canonical_key(self):
        composed = "notes/Résumé.txt"
        decomposed = "notes/re\u0301sume\u0301.txt"
        self.assertEqual(tier.fold(composed), tier.fold(decomposed))
        self.assertEqual(tier.fold(composed + ". "), tier.fold(decomposed))
        self.assertEqual(tier._norm("notes//index.txt"), "notes/index.txt")
        self.assertEqual(tier.twins([composed, decomposed, "notes/日本語.txt"]),
                         [sorted([composed, decomposed])])
        self.assertEqual(tier.twins([composed, "notes/日本語.txt"]), [])

    def test_owner_class_is_preserved_in_neutral_file_and_directory_comparisons(self):
        for glob, path, exact_path in (
            ("manual/Guide", "manual/guide/notes.md", "manual/Guide"),
            ("manual/Guide/**", "manual/guide", "manual/Guide/notes.md"),
        ):
            with self.subTest(rule=glob):
                rules = [(glob, "WALL-LAW"), ("manual/**", "PROSE")]  # a class that asks for the founder (#959)
                mapping = {
                    "rules": [{"glob": rule, "class": klass, "re": tier._glob_re(rule, tier._any_case(klass))}
                              for rule, klass in rules],
                    "trust": {"widening": False},
                }
                self.assertTrue(tier.compute([("A", path)], mapping)["needs"]["founder"])
                self.assertEqual(codeowners.unseen([exact_path, path], mapping), [path])


class Fast(Tmp):
    def repo(self):
        git(self.dir, "init", "-q", "-b", "main")
        put(self.dir, "kept.md", "a\n"); put(self.dir, "gone.md", "a\n"); put(self.dir, "AGENTS.md", "x\n" * 3)
        put(self.dir, "CLAUDE.md", "x\n" * 3)
        git(self.dir, "add", "."); git(self.dir, "commit", "-qm", "base")
        git(self.dir, "update-ref", "refs/remotes/origin/main", "HEAD")
        return git(self.dir, "rev-parse", "HEAD")

    def test_the_change_is_everything_since_the_merge_base_untracked_files_too(self):
        base = self.repo()
        put(self.dir, "kept.md", "b\n"); git(self.dir, "add", "."); git(self.dir, "commit", "-qm", "second\n\nbody")
        os.remove(os.path.join(self.dir, "gone.md")); put(self.dir, "new.txt", "n\n"); put(self.dir, "a b/c\td.txt", "n\n")
        start, changes, messages = fast.change(self.dir, "origin/main")
        self.assertEqual(start, base)
        self.assertEqual(sorted(changes), [("A", "a b/c\td.txt"), ("A", "new.txt"), ("D", "gone.md"), ("M", "kept.md")])
        self.assertEqual([m.strip() for m in messages], ["second\n\nbody"])
        self.assertEqual(fast.change(self.dir, "0" * 40)[0], base)          # no such commit: origin/main instead
        self.assertEqual(fast.change(self.dir, base, history=self.dir)[1], [("M", "kept.md")])  # commits only
        git(self.dir, "update-ref", "-d", "refs/remotes/origin/main")
        self.assertRaises(RuntimeError, fast.change, self.dir, "0" * 40)
        self.assertEqual(fast.check_scan(self.dir, RuntimeError("x"))[0], "FAIL")  # a change that cannot be found is not clean
        self.assertEqual(fast.check_tier(RuntimeError("x"))[0], "note")

    def test_the_tier_line_never_fails_and_the_scan_fails_on_what_it_finds(self):
        base = self.repo()
        self.assertEqual(fast.check_tier((base, [("M", "packages/spine/walk.py")], []))[0], "note")
        self.assertIn("suite", fast.check_tier((base, [("M", "packages/spine/walk.py")], []))[1])
        self.assertEqual(fast.check_scan(self.dir, (base, [("M", "kept.md")], ["m"]))[0], "ok")
        put(self.dir, "kept.md", KEY)
        verdict, words = fast.check_scan(self.dir, (base, [("M", "kept.md"), ("M", ".GitHub/x.yml"), ("A", "sheets/q.md")], []))
        self.assertEqual(verdict, "FAIL")
        self.assertIn("key shape at kept.md:1", words); self.assertIn("cannot see", words)
        self.assertNotIn("sheets", words); self.assertNotIn(KEY, words)
        # a walled path the code-owner file sees is reported, not failed: the code-owner rule and each harness hold it
        put(self.dir, "kept.md", "plain words\n")
        verdict, words = fast.check_scan(self.dir, (base, [("M", "kept.md"), ("A", "sheets/q.md")], []))
        self.assertEqual(verdict, "ok"); self.assertIn("1 walled path(s) in this change", words)
        self.assertNotIn("sheets", words)
        verdict, words = fast.check_scan(self.dir, (base, [("A", "sheets/q.md")], []))
        self.assertEqual(verdict, "ok"); self.assertIn("1 walled path(s) in this change", words)
        self.assertNotIn("sheets", words)

    def test_a_letter_case_twin_of_a_walled_path_fails_the_scan_and_is_not_named(self):
        """The map walls it in any letter case; GitHub reads the code-owner file in exact case and asks nobody."""
        base = self.repo()
        for twin in ("Sheets/q.md", "SHEETS/deep/q.md", "exchange/Founder-Lane/x.md", "exchange/sealed-LANE/x.md", "x/dossier.md",
                     "crucible/answers_1.md", ".ENV", "web/.Env.local", "Sheets"):
            verdict, words = fast.check_scan(self.dir, (base, [("A", twin)], []))
            self.assertEqual(verdict, "FAIL", twin)
            self.assertIn("a wall path the code-owner file cannot see (letter case): changed path 1 of 1", words, twin)
            self.assertNotIn(twin, words); self.assertNotIn(twin.lower(), words.lower())
        verdict, words = fast.check_scan(self.dir, (base, [("M", "kept.md"), ("A", "sheets/q.md"), ("A", "Sheets/q.md")], []))
        self.assertEqual(verdict, "FAIL"); self.assertIn("changed path 3 of 3", words); self.assertNotIn("heets", words)
        # a twin of a wall that is not the founder's own folder fails too, and may be named
        verdict, words = fast.check_scan(self.dir, (base, [("M", "Road/tier.py")], []))
        self.assertEqual(verdict, "FAIL"); self.assertIn("'Road/tier.py'", words)
        # exact case: seen by the code-owner file, reported, not failed
        for own in ("sheets/q.md", "exchange/founder-lane/x.md", "x/MY_DOSSIER.md", "crucible/ANSWERS_1.md", ".env", "web/.env.local"):
            put(self.dir, own, f"{KEY}\n")  # were it opened, its key shape would fail the line
            verdict, words = fast.check_scan(self.dir, (base, [("A", own)], []))
            self.assertEqual((verdict, words), ("ok", "1 changed paths, 0 messages: clean; 1 walled path(s) in this change: "
                                                      "only the founder lands these"), own)

    def test_a_file_that_replaces_or_adds_to_the_entry_file_is_seen_by_the_code_owner_file(self):
        base = self.repo()
        both = [("A", "AGENTS.override.md"), ("A", "CLAUDE.local.md"), ("A", "packages/spine/AGENTS.override.md"),
                ("A", "exchange/SEATED_SENTENCES_2026-09-24.md"), ("M", "road/attack_identity.toml"),
                ("M", "WIRE_GATE_CHECKLIST.md"), ("M", "exchange/MERGED_DRAFTS_PROPOSAL.md")]
        self.assertEqual(codeowners.unseen([p for _s, p in both], tier.load_map()), [])
        self.assertEqual(fast.check_scan(self.dir, (base, both, [])), ("ok", "7 changed paths, 0 messages: clean"))
        self.assertIn("founder", fast.check_tier((base, both[:2], []))[1])  # and the tier line asks for him
        verdict, words = fast.check_scan(self.dir, (base, [("A", "agents.override.md")], []))  # a twin in another case
        self.assertEqual(verdict, "FAIL"); self.assertIn("cannot see (letter case): 'agents.override.md'", words)

    def test_home_directory_paths_fail_the_fast_scan_without_showing_the_value(self):
        base = self.repo()
        account = "fictional-home" + "-case-475"
        windows_separator = chr(92)
        mac_path = "/".join(("", "Users", account, "example.txt"))
        linux_path = "/".join(("", "home", account, "example.txt"))
        cases = {
            "macOS": mac_path,
            "Linux": linux_path,
            "Windows": windows_separator.join(("D:", "Users", account + " With Space", "example.txt")),
            "Windows JSON": (windows_separator * 2).join(("d:", "users", account, "example.txt")),
            "local file URI": "file://localhost" + mac_path,
            "Windows file URI": "/".join(("file://", "D:", "Users", account, "example.txt")),
        }
        cure = " (use a relative path or an environment variable)"
        for kind, home_path in cases.items():
            for context, message_format in (
                ('path = "{}"', 'path: {}'),
                ('Reference file “{}”.', 'Reference file “{}”.'),
                ('|Example file|{}|', '|Example file|{}|'),
            ):
                with self.subTest(kind=kind, context=context):
                    line = context.format(home_path)
                    put(self.dir, "kept.md", f"plain text\n{line}\n")
                    message = message_format.format(home_path)
                    verdict, words = fast.check_scan(self.dir, (base, [("M", "kept.md")], [message]))
                    self.assertFalse(account in words, "the finding exposed the account value")
                    self.assertEqual((verdict, words), ("FAIL", f"home-directory path at kept.md:2{cure}; "
                                                               f"home-directory path at commit message 1:1{cure}"))
                    for text in (line, message):
                        self.assertTrue(fast.printable(text) == "[redacted home-directory path]",
                                        "the printed text was not masked")

    def test_home_directory_parents_and_relative_paths_pass_the_fast_scan(self):
        base = self.repo()
        roots = ("/" + "Users/", "/" + "home/")
        account = "fictional-home" + "-case-475"
        near_neighbors = (
            *roots, roots[1] + "../etc", roots[0] + "./", '$HOME/example.txt', '~/example.txt',
            'docs' + roots[0] + account + '/example.txt', '.' + roots[0] + account + '/example.txt',
            'https://example.edu' + roots[1] + account,
            'https://[2001:db8::1]' + roots[1] + account, 'D:' + roots[0],
        )
        put(self.dir, "kept.md", "\n".join(near_neighbors))
        self.assertEqual(fast.check_scan(self.dir, (base, [("M", "kept.md")], [])),
                         ("ok", "1 changed paths, 0 messages: clean"))
        for text in near_neighbors:
            self.assertEqual(fast.printable(text), text)

    def test_a_home_directory_path_in_a_changed_name_is_never_shown(self):
        base = self.repo()
        account = "fictional-home" + "-case-475"
        name = "/".join(("Road", "path=", "Users", account, "example.txt"))
        put(self.dir, name, KEY)
        verdict, words = fast.check_scan(self.dir, (base, [("A", name)], []))
        self.assertFalse(account in words, "a finding exposed the account value")
        self.assertEqual((verdict, words), (
            "FAIL", "home-directory path at the name of changed path 1 of 1:1 (use a relative path or an environment variable); "
                    "key shape at changed path 1 of 1:1; "
                    "a wall path the code-owner file cannot see (letter case): '[redacted home-directory path]'"))

    def test_public_runner_account_passes_while_lookalikes_and_tracked_tree_are_checked(self):
        base = self.repo()
        runner = "libration-ci"
        allowed = (
            "/".join(("", "Users", runner)),
            "/".join(("", "Users", runner, "stage-macos.sh")),
            "/".join(("", "Users", runner, ".libration-runner")),
            "HOME=" + "/".join(("", "Users", runner)),
        )
        put(self.dir, "kept.md", "\n".join(allowed) + "\n")
        self.assertEqual(fast.check_scan(self.dir, (base, [("M", "kept.md")], [])),
                         ("ok", "1 changed paths, 0 messages: clean"))
        for text in allowed:
            self.assertEqual(fast.printable(text), text)

        windows_separator = chr(92)
        other_account = "fictional-home" + "-case-475"
        refused = (
            ("hyphen suffix", "/".join(("", "Users", runner + "-alice", "x.txt"))),
            ("digit suffix", "/".join(("", "Users", runner + "2", "x.txt"))),
            ("dot suffix", "/".join(("", "Users", runner + ".bak", "x.txt"))),
            ("different case", "/".join(("", "Users", "Libration-ci", "x.txt"))),
            ("Linux home", "/".join(("", "home", runner, "x.txt"))),
            ("Windows home", windows_separator.join(("C:", "Users", runner, "x.txt"))),
            ("mixed line", "/".join(("", "Users", runner, "a")) + " " + "/".join(("", "Users", other_account, "b"))),
        )
        for label, line in refused:
            with self.subTest(case=label):
                put(self.dir, "kept.md", line + "\n")
                verdict, words = fast.check_scan(self.dir, (base, [("M", "kept.md")], []))
                self.assertEqual(verdict, "FAIL")
                self.assertIn("home-directory path at kept.md:1", words)
                self.assertNotIn(other_account, words)

        listed = subprocess.run(["git", "-C", ROOT, "ls-files", "-z"], capture_output=True, check=True, env=own_env())
        tracked = sorted({os.fsdecode(p) for p in listed.stdout.split(b"\0") if p})
        root_head = git(ROOT, "rev-parse", "HEAD")
        changes = [("M", p) for p in tracked
                   if os.path.isfile(os.path.join(ROOT, p)) and not os.path.islink(os.path.join(ROOT, p))]
        self.assertGreater(len(changes), 100)
        verdict, words = fast.check_scan(ROOT, (root_head, changes, []))
        self.assertEqual(verdict, "ok", words)

    def test_a_folder_name_does_not_switch_the_key_shape_scan_off(self):
        """Only a path the MAP classes WALL-FOUNDER is left unopened. A folder that merely carries one of his
        folders' names is nobody's wall (not the map's, the code-owner file's or the sparse list's): it is checked
        out everywhere, so it is opened and scanned like any other path."""
        base = self.repo()
        m = tier.load_map()
        looks = ["web/src/sheets/keys.ts", "packages/spine/sheets/conf.py", "docs/exchange/founder-lane/n.md",
                 "tools/crucible/ANSWERS.py", "web/src/exchange/sealed-lane/k.ts"]
        for path in looks + ["web/src/plain/keys.ts"]:
            self.assertNotIn("founder", tier.NEEDS[tier.classify(path, m)[0]], path)  # no wall by the map
            put(self.dir, path, f"token = '{KEY}'\n")
            verdict, words = fast.check_scan(self.dir, (base, [("A", path)], []))
            self.assertEqual((verdict, words), ("FAIL", f"key shape at {path}:1"), path)
            put(self.dir, path, "nothing here\n")
            self.assertEqual(fast.check_scan(self.dir, (base, [("A", path)], [])), ("ok", "1 changed paths, 0 messages: clean"), path)
        put(self.dir, looks[0], f"{KEY}\n")
        verdict, words = fast.check_scan(self.dir, (base, [("A", "sheets/q.md"), ("M", looks[0])], []))  # beside a real one
        self.assertEqual((verdict, words), ("FAIL", "key shape at web/src/sheets/keys.ts:1"))
        # the other walls are opened too: only the founder's own class is not
        for path in ("road/x.py", ".github/workflows/x.yml", "3_Engineering.md", "PRODUCT_RULINGS.md", "db/apply_harness.py"):
            self.assertTrue(tier.walled(tier.classify(path, m)[0]), path)  # a wall: his, or an approver's (#959)
            put(self.dir, path, f"{KEY}\n")
            self.assertEqual(fast.check_scan(self.dir, (base, [("M", path)], [])), ("FAIL", f"key shape at {path}:1"), path)
        # a name with a control character fails, whatever a part of it looks like
        for name in ("a\nsheets/x", "docs/a\nexchange/founder-lane/x.md", "b\tcrucible/ANSWERS_1.md", "web/a\x7f/.env"):
            if tier.classify(name, m)[0] == "WALL-FOUNDER":
                continue  # (the map's own any-place rules still make such a name his)
            verdict, words = fast.check_scan(self.dir, (base, [("A", name)], []))
            self.assertEqual((verdict, words), ("FAIL", "control character in a path name (changed path 1 of 1)"), name)
        self.assertEqual(fast.check_scan(self.dir, (base, [("A", "a\nsheets/x")], []))[0], "FAIL")  # the brief's own name

    def test_a_path_the_agents_machine_cannot_write_is_refused_and_does_not_empty_the_work_tree(self):
        """#747. A change that adds a path longer than the agents' machine can write (here 1,217 bytes, every name
        within 255, so Linux and the workflow check it out) is refused by the fast checks, or weighed with the founder.
        Found in the attack on #732, round one: there before it on main, neither touched nor made reachable by it.
        On the agents' Mac a checkout stops at the first path it cannot write. A fresh clone and road/clone-for-agents
        then hold nothing that sorts after it (here nothing at all: no entry file, no Card, no walls), and a pull of
        it fails and leaves the clone at the commit before, for every later change too."""
        origin = os.path.join(self.dir, "origin")
        put(origin, "CLAUDE.md", "the entry file\n"); put(origin, "AGENTS.md", "the entry file\n")
        put(origin, "3_Engineering.md", "the law\n"); put(origin, "README.md", "plain\n")
        git(origin, "init", "-q", "-b", "main"); git(origin, "add", "-A"); git(origin, "commit", "-qm", "base")
        base = git(origin, "rev-parse", "HEAD")
        long = "!notes/" + "/".join(["x" * 200] * 6) + "/a.md"  # 1,217 bytes, a document; it sorts before every wall
        blob = subprocess.run(["git", "-C", origin, "hash-object", "-w", "--stdin"], input="words\n", capture_output=True,
                              text=True, check=True, env=own_env()).stdout.strip()
        index = dict(own_env(), GIT_INDEX_FILE=os.path.join(self.dir, "index"))
        for args in (["read-tree", base], ["update-index", "--add", "--cacheinfo", f"100644,{blob},{long}"]):
            subprocess.run(["git", "-C", origin, *args], check=True, env=index)
        tree = subprocess.run(["git", "-C", origin, "write-tree"], capture_output=True, text=True, check=True, env=index).stdout.strip()
        git(origin, "update-ref", "refs/heads/main", git(origin, "commit-tree", tree, "-p", base, "-m", "one new document"))
        found = fast.change(origin, base, history=origin)
        self.assertEqual(found[1], [("A", long)])  # the change is that one path
        answer = tier.compute(found[1], tier.load_map())
        verdict, words = fast.check_scan(origin, found, history=origin)
        clone = os.path.join(self.dir, "clone")
        subprocess.run(["git", "clone", "-q", "file://" + origin, clone], capture_output=True, env=own_env())
        short = len(long.encode()) >= os.pathconf(self.dir, "PC_PATH_MAX")  # 1,024 on the agents' Mac, 4,096 on Linux
        self.assertEqual(os.path.exists(os.path.join(clone, "CLAUDE.md")), not short)  # what git does here; no cure changes it
        self.assertTrue(verdict == "FAIL" or answer["needs"]["founder"], f"{answer['line']}; and the scan: {words}")

    def test_an_attributes_file_that_makes_git_write_other_bytes_at_a_wall_file_is_weighed_as_that_wall(self):
        """#748. A `.gitattributes` whose rules reach a wall file (here `working-tree-encoding`: every checkout writes
        other bytes at the wall's place, and `git status` says nothing) asks the founder, or is refused by the scan.
        Found in the attack on #732, round one: there before it on main, neither touched nor made reachable by it."""
        origin = os.path.join(self.dir, "origin")
        walls = {"CLAUDE.md": "the entry file\n", "AGENTS.md": "the entry file\n", "design/console/DESIGN.md": "his words\n"}
        for name, text in walls.items():
            put(origin, name, text)
        git(origin, "init", "-q", "-b", "main"); git(origin, "add", "-A"); git(origin, "commit", "-qm", "base")
        base = git(origin, "rev-parse", "HEAD")
        cases = ((".gitattributes", "CLAUDE.md working-tree-encoding=UTF-32\nAGENTS.md working-tree-encoding=UTF-32\n", "CLAUDE.md"),
                 ("design/console/.gitattributes", "DESIGN.md working-tree-encoding=UTF-32\n", "design/console/DESIGN.md"))
        for k, (attributes, text, wall) in enumerate(cases):
            with self.subTest(path=attributes):
                git(origin, "reset", "-q", "--hard", base)
                put(origin, attributes, text); git(origin, "add", "--", attributes); git(origin, "commit", "-qm", "one attributes file")
                found = fast.change(origin, base, history=origin)
                self.assertEqual(found[1], [("A", attributes)])  # the change is that one file; no wall path is in it
                clone = os.path.join(self.dir, f"clone{k}")
                git(self.dir, "clone", "-q", "file://" + origin, clone)
                with open(os.path.join(clone, wall), "rb") as fh:
                    self.assertNotEqual(fh.read(), walls[wall].encode())  # what git does at checkout; no cure changes it
                self.assertEqual(git(clone, "status", "--porcelain"), "")  # and it says nothing
                answer = tier.compute(found[1], tier.load_map())
                verdict, words = fast.check_scan(origin, found, history=origin)
                self.assertTrue(answer["needs"]["founder"] or verdict == "FAIL", f"{answer['line']}; and the scan: {words}")

    # #747. A tree that a machine which clones this repository cannot write must not land. The bound (measured on the
    # agents' Mac, FAILURE-MODES in the pull request): a whole relative path of at most 512 bytes of UTF-8 and a name of
    # at most 255 bytes (and at most 255 UTF-16 units once decomposed), each in the longer of the stored and the
    # decomposed form; a symbolic link's target at most 512 bytes; no name git itself refuses (`.git` in any form,
    # `git~1`). There a whole path of 1,023 bytes arrives and 1,024 does not: the bound leaves 511 bytes for the
    # clone's own folder (137 the largest in use), and main's longest path is 77 bytes.

    def test_a_tree_within_the_bound_arrives_whole_and_a_path_over_it_is_refused_by_position(self):
        base = self.repo()
        u_dia_macron = chr(0x1D6)  # two bytes stored, three UTF-16 units (five bytes) once decomposed
        refused = {
            "a path of 513 bytes": [("A", a_path_of(513))],
            "a name of 256 bytes": [("A", "notes/" + "n" * 253 + ".md")],
            "a path within the bound composed, over it decomposed": [("A", "notes/" + "/".join([chr(0xE9) * 120] * 2) + "/a.md")],
            "a name of 258 bytes in 86 characters (over Linux's name limit only)": [("A", "notes/" + chr(0x6587) * 86)],
            "a name of 175 bytes, 261 UTF-16 units decomposed (over the units only)": [("A", "n/" + u_dia_macron * 86 + ".md")],
            "a path made long by a rename": [("D", "kept.md"), ("A", a_path_of(600))],
            "a symbolic link whose target is over the bound": [("A", "notes/link")],
            "a name git refuses (.git)": [("A", "notes/.git/config")],
            "a name git refuses (.GIT.)": [("A", "notes/.GIT./config")],
            "a name git refuses (zero-width .git)": [("A", "notes/." + chr(0x200C) + "git/config")],
            "a name git refuses (git~1)": [("A", "notes/GIT~1/config")],
        }
        os.makedirs(os.path.join(self.dir, "notes"))
        os.symlink("t" * 513, os.path.join(self.dir, "notes", "link"))
        for label, changes in refused.items():
            with self.subTest(label=label):
                verdict, words = fast.check_scan(self.dir, (base, changes, []))
                self.assertEqual(verdict, "FAIL", words)
                self.assertIn(f"changed path {len(changes)} of {len(changes)}", words)  # by its place,
                self.assertNotIn(changes[-1][1], words)                                   # never by its name
        os.remove(os.path.join(self.dir, "notes", "link"))
        os.symlink("t" * 512, os.path.join(self.dir, "notes", "link"))
        accepted = {
            "a path of 512 bytes": a_path_of(512), "a name of 255 bytes": "notes/" + "n" * 252 + ".md",
            "a path of 200 bytes": a_path_of(200), "a name of 99 bytes in CJK": "notes/" + chr(0x6587) * 32 + ".md",
            "a name of 100 bytes in Devanagari": "notes/" + chr(0x915) * 32 + "a.md",
            "a link whose target is 512 bytes": "notes/link", "a deep tree of short names, 512 bytes": "/".join(["a"] * 255) + ".md",
            "a name like .git that git keeps (.git~1)": "notes/.git~1/x.md"}
        for label, path in accepted.items():
            with self.subTest(label=label):
                self.assertEqual(fast.check_scan(self.dir, (base, [("A", path)], []))[0], "ok")
        # and through real git here: a tree that holds a path at the bound arrives whole
        origin = os.path.join(self.dir, "origin")
        put(origin, "CLAUDE.md", "the entry file\n"); put(origin, a_path_of(512), "words\n")
        git(origin, "init", "-q", "-b", "main"); git(origin, "add", "-A"); git(origin, "commit", "-qm", "at the bound")
        clone = os.path.join(self.dir, "c")
        subprocess.run(["git", "clone", "-q", "file://" + origin, clone], capture_output=True, check=True, env=own_env())
        self.assertTrue(os.path.isfile(os.path.join(clone, "CLAUDE.md")) and os.path.isfile(os.path.join(clone, a_path_of(512))))

    def test_a_link_target_is_measured_from_git_not_only_from_the_tree_under_check(self):
        """A link git records (mode 120000) is measured from git's own object (its size, nothing fetched), so a target
        no machine here could write (1,024 bytes: the agents' Mac cannot make the link, so no tree here holds it) is
        refused all the same. A link whose target can be measured neither from git nor from the tree is refused."""
        origin = os.path.join(self.dir, "origin")
        put(origin, "CLAUDE.md", "the entry file\n")
        git(origin, "init", "-q", "-b", "main"); git(origin, "add", "-A"); git(origin, "commit", "-qm", "base")
        git(origin, "config", "uploadpack.allowFilter", "true")
        base = git(origin, "rev-parse", "HEAD")
        empty = os.path.join(self.dir, "a tree that holds nothing"); os.makedirs(empty)
        for size, verdict in ((1024, "FAIL"), (513, "FAIL"), (512, "ok")):
            with self.subTest(target=size):
                blob = subprocess.run(["git", "-C", origin, "hash-object", "-w", "--stdin"], input="t" * size, capture_output=True,
                                      text=True, check=True, env=own_env()).stdout.strip()
                index = dict(own_env(), GIT_INDEX_FILE=os.path.join(self.dir, f"index{size}"))
                for args in (["read-tree", base], ["update-index", "--add", "--cacheinfo", f"120000,{blob},notes/link"]):
                    subprocess.run(["git", "-C", origin, *args], check=True, env=index)
                tree = subprocess.run(["git", "-C", origin, "write-tree"], capture_output=True, text=True, check=True, env=index).stdout.strip()
                git(origin, "update-ref", "refs/heads/main", git(origin, "commit-tree", tree, "-p", base, "-m", "a link"))
                found = fast.change(empty, base, history=origin)
                self.assertEqual(found[1], [("A", "notes/link")])
                v, words = fast.check_scan(empty, found, history=origin)
                self.assertEqual(v, verdict, words)
        # history without the link's object (a partial clone, as the workflow's) and no tree that holds it: refused
        partial = os.path.join(self.dir, "partial")
        subprocess.run(["git", "clone", "-q", "--filter=blob:none", "--no-checkout", "file://" + origin, partial],
                       capture_output=True, check=True, env=own_env())
        found = fast.change(empty, base, history=partial)
        with patch.dict(os.environ, {"GIT_NO_LAZY_FETCH": "1"}):
            v, words = fast.check_scan(empty, found, history=partial)
        self.assertEqual(v, "FAIL", words); self.assertIn("cannot be measured", words); self.assertNotIn("notes/link", words)

    def test_a_path_already_over_the_bound_in_the_tree_refuses_any_change(self):
        """A tree that holds such a path (landed by another road) is refused whatever the change: it blocks every clone."""
        with patch.object(fast, "tree_after", return_value={"kept.md", a_path_of(600)}):
            verdict, words = fast.check_scan(self.dir, ("fictional-tree", [("M", "kept.md")], []))
        self.assertEqual(verdict, "FAIL"); self.assertIn("proposed tree", words); self.assertNotIn(a_path_of(600), words)

    # #748. A file that tells git to write other bytes than the reviewed ones at checkout is a change to the checks,
    # wherever it sits. Measured (FAILURE-MODES): `.gitattributes` (working-tree-encoding, text/eol, ident; and filter=lfs
    # on the agents' machine, whose configuration declares that filter required while its program is absent, which empties
    # the clone) at the root, in a prose folder, in a twin-named folder, in a wall folder; `.lfsconfig` steers that filter.
    # Cleared by the same measurement: `.gitmodules`, `.gitignore` (a wall already), `.mailmap`: they keep their class.

    def test_every_file_git_reads_to_decide_what_a_clone_writes_is_a_change_to_the_checks(self):
        base = self.repo()
        m = tier.load_map()
        everything = ("suite", "attack", "founder")
        for name in (".gitattributes", ".lfsconfig"):
            for where in ("", "docs/", "design/console/", "road/", "packages/spine/tests/", "web/src/console/", "a/b/c/"):
                path = where + name
                with self.subTest(path=path):
                    needs = tier.compute([("A", path)], m)["needs"]
                    self.assertEqual([f for f in everything if not needs[f]], [], path)
                    self.assertEqual(codeowners.unseen([path], m), [])  # the code-owner file asks the founder
            for twin in (name.upper(), "Design/console/" + name, name.replace("s", chr(0x17F)), "docs/" + name + "."):
                with self.subTest(path=ascii(twin)):
                    needs = tier.compute([("A", twin)], m)["needs"]
                    self.assertEqual([f for f in everything if not needs[f]], [], ascii(twin))
                    if twin.startswith("Design/"):
                        # #959: the folder no longer holds a file that asks for him (its design law asks for an
                        # approver), so its twin is no wall of his; the file itself, spelled as the map spells it,
                        # asks for him, and the code-owner file sees it
                        self.assertEqual(codeowners.unseen([twin], m), [], ascii(twin))
                        self.assertEqual(fast.check_scan(self.dir, (base, [("A", twin)], []))[0], "ok", ascii(twin))
                    else:
                        self.assertEqual(fast.check_scan(self.dir, (base, [("A", twin)], []))[0], "FAIL", ascii(twin))
        for name, klass in ((".gitmodules", "UNKNOWN"), (".mailmap", "UNKNOWN"), (".gitignore", "WALL-CHECKS")):
            self.assertEqual(tier.classify(name, m)[0], klass, name)  # cleared by measurement: as they were

    def made_tree(self):
        """A small tree `check-fast` passes on: a stand-in oracle (as the `fixed` test makes), two test modules
        that reach no database, the road's own two test files as stand-ins, the map and its code-owner file."""
        tree = os.path.join(self.dir, "tree")
        put(tree, "evals/run_evals.py", textwrap.dedent("""
            GATES = [("canon-pins", "python3 -c pass"), ("spine-statespec", "false"), ("db-apply", "false")]
            GATE_CHECKS = [("pii-lint", "python3 -m unittest packages.spine.tests.test_register")]
            GATE_CHECK_WAIVERS = {}
            def run_card_guard(): return True
            """))
        passing = "import unittest\nclass T(unittest.TestCase):\n    def test_ok(self): pass\n"
        put(tree, f"{suite.TESTS}/test_register.py", passing); put(tree, f"{suite.TESTS}/test_plain.py", passing)
        put(tree, "road/test_road.py", "pass\n"); put(tree, "road/test_checks.py", "pass\n")
        with open(os.path.join(HERE, "path_map.toml"), encoding="utf-8") as fh:
            put(tree, "road/path_map.toml", fh.read())
        put(tree, ".github/CODEOWNERS", codeowners.render(tier.load_map()))
        put(tree, "road/requirements.txt", DependencyLocks.options + DependencyLocks.pin)
        put(tree, f"{suite.TESTS}/db_util.py", DependencyLocks.service)
        put(tree, "Dockerfile", "FROM node:26-slim@sha256:" + "a" * 64 + "\n"
            + "FROM python:3.14-slim@sha256:" + "b" * 64 + "\n")
        put(tree, "AGENTS.md", "x\n"); put(tree, "CLAUDE.md", "x\n")
        git(tree, "init", "-q", "-b", "main"); git(tree, "add", "-A"); git(tree, "commit", "-qm", "the tree")
        git(tree, "update-ref", "refs/remotes/origin/main", "HEAD")
        return tree

    def run_fast(self, tree):
        """-> (exit code, {check: verdict}, the last line)"""
        with contextlib.redirect_stdout(io.StringIO()) as out:
            code = fast.main(["--tree", tree])
        lines = out.getvalue().split("\n")[:-1]
        self.assertEqual([line for line in lines if line.lstrip().startswith("::")], [])  # no line is a command to the runner
        checks = {m.group(2): m.group(1) for m in (re.match(r"(ok|note|FAIL) +[0-9.]+s  ([^:]+):", line) for line in lines) if m}
        return code, checks, lines[-1]

    def test_fast_accepts_an_earlier_named_stage_but_still_requires_external_pins(self):
        tree = self.made_tree()
        pinned = "FROM --platform=linux/amd64 python:3.14-slim@sha256:" + "a" * 64 + " AS Installed\n"
        for stages, expected in ((pinned + "FROM installed AS Run\nFROM run\n", "ok"),
                                 ("FROM scratch AS empty\nFROM empty\n", "ok"),
                                 (pinned + "FROM python:3.14-slim AS loose\nFROM loose\n", "FAIL"),
                                 ("FROM later\n" + pinned + "FROM installed AS later\n", "FAIL")):
            with self.subTest(stages=stages):
                put(tree, "Dockerfile", stages)
                code, checks, _ = self.run_fast(tree)
                self.assertEqual(checks["dependency locks"], expected)
                self.assertEqual(code, 0 if expected == "ok" else 1)

    def test_pinned_stage_alias_on_a_continuation_line(self):
        tree = self.made_tree()
        base = "FROM python:3.14-slim@sha256:" + "a" * 64
        for separator in (" ", " \\\n    "):
            with self.subTest(separator=separator):
                put(tree, "Dockerfile", base + separator + "AS build\nFROM build\n")
                code, checks, _ = self.run_fast(tree)
                self.assertEqual((code, checks["dependency locks"]), (0, "ok"))

    def test_hash_required_wheel_accepts_an_inline_dependency_comment(self):
        tree = self.made_tree()
        pin = DependencyLocks.pin.rstrip()
        for comment in ("", "  # required by example-app"):
            with self.subTest(comment=comment):
                put(tree, "road/requirements.txt", DependencyLocks.options + pin + comment + "\n")
                code, checks, _ = self.run_fast(tree)
                self.assertEqual((code, checks["dependency locks"]), (0, "ok"))

    def test_fast_check_rejects_a_database_image_without_a_digest(self):
        tree = self.made_tree()
        for source in ('IMAGE = "pgvector/pgvector:pg18"\n', 'IMAGE = "scratch"\n', ''):
            with self.subTest(source=source):
                put(tree, f"{suite.TESTS}/db_util.py", source)
                code, checks, _ = self.run_fast(tree)
                self.assertEqual(checks["dependency locks"], "FAIL")
                self.assertEqual(code, 1)

    def test_check_fast_reports_read_errors_by_changed_path_ordinal(self):
        tree = self.made_tree()
        unreadable = put(tree, "notes.txt", "fictional notes\n")
        commit(tree, "fictional inventory", **{"intro.txt": "fictional introduction\n", "result.txt": KEY})
        blocked_file = mock_open()
        blocked_file.return_value.read.side_effect = OSError(5, "fictional read error", "fictional details.txt")

        def open_for_scan(path, *args, **kwargs):
            if path == unreadable:
                return blocked_file(path, *args, **kwargs)
            return open(path, *args, **kwargs)

        for history in ([], ["--history", tree]):
            with self.subTest(using_history=bool(history)), contextlib.redirect_stdout(io.StringIO()) as out:
                with patch.object(scan, "open", create=True, side_effect=open_for_scan):
                    self.assertEqual(fast.main(["--tree", tree, *history]), 1)
                line = next(line for line in out.getvalue().splitlines() if "  scan: " in line)
                self.assertTrue(line.startswith("FAIL"))
                self.assertEqual(line.split("  scan: ", 1)[1],
                                 "could not read file contents (changed path 2 of 3); key shape at result.txt:1")

    def test_check_fast_itself_exits_1_when_a_line_fails_or_a_check_cannot_run(self):
        tree = self.made_tree()
        every = ["tier", "scan", "expected failures", "road/test_checks.py", "road/test_road.py", "card", "pins", "pii-lint", "entry files",
                 "size caps", "code owners", "dependency locks", "tests"]
        code, checks, last = self.run_fast(tree)
        self.assertEqual((code, list(checks)), (0, every))        # every line is run, the scan among them
        self.assertEqual(sorted(set(checks.values())), ["note", "ok"]); self.assertIn("check-fast: PASS", last)
        put(tree, "notes.txt", f"token = {KEY}\n")                # one line fails: the scan finds a key shape
        code, checks, last = self.run_fast(tree)
        self.assertEqual((code, [c for c, v in checks.items() if v == "FAIL"]), (1, ["scan"]))
        self.assertIn("check-fast: FAIL", last); self.assertIn("(1 failed)", last)
        os.remove(os.path.join(tree, "notes.txt"))
        put(tree, "road/test_road.py", 'print("::error::x\\n  ::notice::y\\tz"); raise SystemExit(1)\n')
        code, checks, last = self.run_fast(tree)                   # a failing command's own words are printed, and
        self.assertEqual((code, [c for c, v in checks.items() if v == "FAIL"]), (1, ["road/test_road.py"]))  # none of
        git(tree, "checkout", "-q", "--", "road/test_road.py")     # them as a line that begins with `::` (run_fast)
        put(tree, "road/path_map.toml", "not a map =\n")          # a check cannot run: it raises, and has not passed
        code, checks, last = self.run_fast(tree)
        self.assertEqual((code, [c for c, v in checks.items() if v == "FAIL"]), (1, ["code owners"]))
        git(tree, "checkout", "-q", "--", "road/path_map.toml")
        put(tree, f"{suite.TESTS}/test_plain.py", "import unittest\nclass T(unittest.TestCase):\n    def test_no(self): self.fail('x')\n")
        code, checks, last = self.run_fast(tree)                   # a red test module fails the `tests` line
        self.assertEqual((code, [c for c, v in checks.items() if v == "FAIL"]), (1, ["tests"]))
        git(tree, "checkout", "-q", "--", f"{suite.TESTS}/test_plain.py")
        self.assertEqual(self.run_fast(tree)[0], 0)                # and the tree as it was passes again

    def test_check_fast_names_only_affected_marks_including_one_removed_with_its_path(self):
        tree = self.made_tree()
        changed = f"{suite.TESTS}/test_marks.py"
        removed = f"{suite.TESTS}/test_removed.py"
        marked_test = '''\
import unittest

class Sample(unittest.TestCase):
    @unittest.expectedFailure
    def test_changed(self):
        """EXPECTED_FAILURE: The sample writer produces a receipt.
        EXPECTED_FAILURE_PATH: packages/spine/writer.py
        """
        self.fail('fictional receipt pending')

    @unittest.expectedFailure
    def test_unrelated(self):
        """EXPECTED_FAILURE: The sample reader produces a receipt.
        EXPECTED_FAILURE_PATH: packages/spine/reader.py
        """
        self.fail('fictional receipt pending')
'''
        commit(tree, "marks", **{
            changed: marked_test,
            removed: marked_test.split("\n    @unittest.expectedFailure\n    def test_unrelated", 1)[0]
            .replace("test_changed", "test_removed").replace("writer.py", "old_writer.py"),
            "packages/spine/old_writer.py": "pass\n",
        })
        git(tree, "update-ref", "refs/remotes/origin/main", "HEAD")
        put(tree, "packages/spine/writer.py", "pass\n")
        put(tree, "packages/spine/writer.py.bak", "pass\n")
        os.remove(os.path.join(tree, removed))
        os.remove(os.path.join(tree, "packages/spine/old_writer.py"))

        with contextlib.redirect_stdout(io.StringIO()) as out:
            self.assertEqual(fast.main(["--tree", tree]), 0)
        output = out.getvalue()
        self.assertIn("expected failures:", output)
        self.assertIn("test_marks.Sample.test_changed", output)
        self.assertIn("test_removed.Sample.test_removed", output)
        self.assertIn("The sample writer produces a receipt.", output)
        self.assertNotIn("test_unrelated", output)

    def test_check_fast_reports_current_trigger_matches_when_history_omits_test_blobs(self):
        tree = self.made_tree()
        path = f"{suite.TESTS}/test_plain.py"
        removed = f"{suite.TESTS}/test_old.py"
        base = commit(tree, "base", **{removed: textwrap.dedent('''
            import unittest
            class Previous(unittest.TestCase):
                @unittest.expectedFailure
                def test_receipt(self):
                    """EXPECTED_FAILURE: The original fictional writer produces a receipt.
                    EXPECTED_FAILURE_PATH: packages/spine/writer.py
                    """
                    self.fail("fictional receipt missing")
        ''')})
        candidate = commit(tree, "candidate", **{
            "packages/spine/writer.py": "pass\n",
            removed: "import unittest\nclass Corrected(unittest.TestCase):\n    def test_receipt(self): pass\n",
            path: textwrap.dedent('''
                import unittest
                class Sample(unittest.TestCase):
                    @unittest.expectedFailure
                    def testCurrent(self):
                        """EXPECTED_FAILURE: The fictional writer produces a receipt.
                        EXPECTED_FAILURE_PATH: packages/spine/writer.py
                        """
                        self.fail("fictional receipt missing")
            '''),
        })
        git(tree, "config", "uploadpack.allowFilter", "true")
        history = os.path.join(self.dir, "history")
        git(self.dir, "clone", "-q", "--no-checkout", "--filter=blob:none", "file://" + tree, history)
        git(history, "remote", "set-url", "origin", "file://" + os.path.join(self.dir, "absent"))
        self.assertEqual(git(history, "rev-parse", "HEAD"), candidate)
        with contextlib.redirect_stdout(io.StringIO()) as out:
            self.assertEqual(fast.main(["--tree", tree, "--history", history, "--base", base]), 0)
        output = out.getvalue()
        self.assertIn("test_plain.Sample.testCurrent: The fictional writer produces a receipt.", output)
        self.assertIn(f"base test source unavailable: {path}", output)
        self.assertIn(f"base test source unavailable: {removed}", output)
        self.assertNotIn("test_old.Previous.test_receipt", output)

        base_tests = os.path.join(self.dir, "base-tests")
        git(self.dir, "clone", "-q", "--no-checkout", "--filter=blob:none", "file://" + tree, base_tests)
        git(base_tests, "sparse-checkout", "set", "--no-cone", f"/{suite.TESTS}/test*.py")
        git(base_tests, "checkout", "-q", base)
        git(base_tests, "remote", "set-url", "origin", "file://" + os.path.join(self.dir, "absent"))
        with contextlib.redirect_stdout(io.StringIO()) as out:
            self.assertEqual(fast.main([
                "--tree", tree, "--history", history, "--base", base, "--base-tests", base_tests,
            ]), 0)
        output = out.getvalue()
        self.assertIn("test_old.Previous.test_receipt: The original fictional writer produces a receipt.", output)
        self.assertNotIn("base test source unavailable:", output)

    def test_the_tests_line_fails_on_a_red_module_and_on_a_module_that_runs_no_test(self):
        tree = os.path.join(self.dir, "tree")
        put(tree, f"{suite.TESTS}/test_green.py", "import unittest\nclass T(unittest.TestCase):\n    def test_ok(self): pass\n")
        put(tree, f"{suite.TESTS}/test_red.py", "import unittest\nclass T(unittest.TestCase):\n    def test_no(self): self.fail('x')\n")
        put(tree, f"{suite.TESTS}/test_none.py", "import unittest\n")
        self.assertEqual(fast.tests(tree, ["test_green"], 2)[0], "ok")
        verdict, words = fast.tests(tree, ["test_green", "test_red"], 2)
        self.assertEqual(verdict, "FAIL"); self.assertIn("FAIL: test_no", words)
        self.assertEqual(fast.tests(tree, ["test_green", "test_red"], 1)[0], "FAIL")   # in one process with a green one
        self.assertEqual(fast.tests(tree, ["test_none"], 2)[0], "FAIL")               # ran nothing: has not passed
        self.assertEqual(fast.tests(tree, ["test_green", "test_none"], 2)[0], "FAIL")  # beside a green process
        self.assertEqual(fast.tests(tree, [], 2)[0], "FAIL")                          # no module at all

    def test_the_entry_files_and_the_caps_bind_once_main_meets_them(self):
        base = self.repo()
        self.assertEqual(fast.check_entry(self.dir, base)[0], "ok")
        put(self.dir, "CLAUDE.md", "y\n")
        self.assertEqual(fast.check_entry(self.dir, base)[0], "FAIL")       # main's two are equal: the rule binds
        self.assertEqual(fast.check_caps(self.dir, base)[0], "ok")
        put(self.dir, "AGENTS.md", "x\n" * 81); put(self.dir, "REVIEW.md", "x\n" * 121)
        verdict, words = fast.check_caps(self.dir, base)
        self.assertEqual(verdict, "FAIL")                                   # main's AGENTS.md is within its cap
        self.assertIn("AGENTS.md 81/80 OVER", words); self.assertIn("REVIEW.md 121/120 OVER", words)  # new on main: binds
        put(self.dir, "AGENTS.md", "x\n" * 80); put(self.dir, "REVIEW.md", "x\n" * 120)
        self.assertEqual(fast.check_caps(self.dir, base)[0], "ok")
        git(self.dir, "add", "."); put(self.dir, "3_Engineering.md", "x\n" * 400); git(self.dir, "add", ".")
        git(self.dir, "commit", "-qm", "old files: unequal entry files, a long law"); old = git(self.dir, "rev-parse", "HEAD")
        put(self.dir, "3_Engineering.md", "x\n" * 500)
        self.assertEqual(fast.check_caps(self.dir, old)[0], "note")         # main's own is over: report only
        self.assertIn("report only (main: 400)", fast.check_caps(self.dir, old)[1])
        self.assertEqual(fast.check_entry(self.dir, old)[0], "note")        # main's own two differ: report only
        self.assertEqual(fast.check_caps(self.dir, None)[0], "FAIL")        # main cannot be read: the caps bind
        self.assertEqual(fast.check_caps(self.dir, "0" * 40)[0], "FAIL")
        self.assertEqual(fast.check_entry(self.dir, None)[0], "FAIL")
        self.assertIsNone(fast.on_main(self.dir, old, "no-such-file.md"))

    def test_check_fast_runs_every_road_test_module_of_the_tree_the_attacks_included(self):
        """The road's own test run is every `road/test_*.py` of the tree under check, not a list that a new module
        (a reviewer's attack, as written) could miss."""
        got = fast.road_tests(ROOT)
        self.assertEqual(got, sorted("road/" + n for n in os.listdir(HERE) if re.fullmatch(r"test_[\w]*\.py", n)))
        self.assertTrue({"road/test_road.py", "road/test_checks.py", "road/test_approve_attack_a.py",
                         "road/test_approve_attack_c.py"} <= set(got))
        tree = os.path.join(self.dir, "t")
        for name in ("test_road.py", "test_x.py", "x_test.py", "test_y.txt", "helper.py"):
            put(tree, "road/" + name)
        self.assertEqual(fast.road_tests(tree), ["road/test_road.py", "road/test_x.py"])
        with open(os.path.join(HERE, "check-fast"), encoding="utf-8") as fh:
            self.assertIn("for name in road_tests(tree):", fh.read())

    def test_the_code_owner_file_must_be_the_generators_output_for_the_trees_own_map(self):
        with open(os.path.join(HERE, "path_map.toml"), encoding="utf-8") as fh:
            put(self.dir, "road/path_map.toml", fh.read())
        self.assertEqual(fast.check_owners(self.dir)[0], "FAIL")            # no file yet
        put(self.dir, ".github/CODEOWNERS", codeowners.render(tier.load_map()))
        self.assertEqual(fast.check_owners(self.dir)[0], "ok")
        put(self.dir, ".github/CODEOWNERS", codeowners.render(tier.load_map()).replace("/road/", "/roads/"))
        self.assertEqual(fast.check_owners(self.dir)[0], "FAIL")

    def test_a_command_that_fails_shows_its_last_lines(self):
        self.assertEqual(fast.command(self.dir, [sys.executable, "-c", "pass"])[0], "ok")
        verdict, words = fast.command(self.dir, [sys.executable, "-c", "import sys; print('why'); sys.exit(3)"])
        self.assertEqual(verdict, "FAIL"); self.assertIn("exit 3", words); self.assertIn("why", words)
        self.assertEqual(fast.command(self.dir, ["no-such-program-on-this-path"])[0], "FAIL")


def workflow(name):
    with open(os.path.join(ROOT, ".github", "workflows", name), encoding="utf-8") as fh:
        return fh.read()


def steps(text):
    """The steps of a workflow file, each as its lines: from a line `      - ...` to the next such line or to a
    line that stands further left. (The two files keep one indentation; a test below holds them to it.)"""
    found, current = [], None
    for line in text.split("\n"):
        if line.startswith("      - "):
            current = [line]
            found.append(current)
        elif current is not None and line.strip() and not line.startswith("        "):
            current = None
        elif current is not None:
            current.append(line)
    return found


def run_of(step):
    """The script of a step ("" when it has none): the words after `run:`, or the block under it."""
    for i, line in enumerate(step):
        found = re.match(r"(?:      - |        )run:\s*(.*)$", line)
        if found:
            if found.group(1) not in ("|", ">", "|-", ">-"):
                return found.group(1)
            return "\n".join(l for l in step[i + 1:] if l.startswith("          ") or not l.strip())
    return ""


def block(step, key):
    """The lines of a `key: |` block of a step, stripped; [] when the step has none."""
    for i, line in enumerate(step):
        if line.strip() == f"{key}: |":
            indent = len(line) - len(line.lstrip()) + 2
            lines = []
            for l in step[i + 1:]:
                if l.strip() and len(l) - len(l.lstrip()) < indent:
                    break
                lines.append(l.strip())
            return [l for l in lines if l]
    return []


def the_sparse_list():
    """The one sparse list, as road/clone-for-agents holds it between its two marks."""
    with open(os.path.join(HERE, "clone-for-agents"), encoding="utf-8") as fh:
        text = fh.read()
    return text.split("<<'SPARSE'\n", 1)[1].split("\nSPARSE\n", 1)[0].split("\n")


def kept_by_git(folder, patterns, names):
    """The names git's own sparse code keeps in a work tree, for a sparse list (not cone mode)."""
    os.makedirs(folder)
    git(folder, "init", "-q", "-b", "main")
    git(folder, "config", "core.sparseCheckout", "true"); git(folder, "config", "core.sparseCheckoutCone", "false")
    blob = subprocess.run(["git", "-C", folder, "hash-object", "-w", "--stdin"], input=b"", capture_output=True, check=True).stdout.strip()
    subprocess.run(["git", "-C", folder, "update-index", "--add", "-z", "--index-info"], check=True,
                   input=b"".join(b"100644 " + blob + b"\t" + os.fsencode(n) + b"\0" for n in names))
    git(folder, "commit", "-qm", "names")
    put(os.path.join(folder, ".git", "info"), "sparse-checkout", "\n".join(patterns) + "\n")
    git(folder, "read-tree", "-m", "-u", "HEAD"); git(folder, "checkout-index", "-a", "-q")  # the kept files, on disk
    listed = subprocess.run(["git", "-C", folder, "ls-files", "-t", "-z"], capture_output=True, check=True).stdout.split(b"\0")
    return {os.fsdecode(e[2:]) for e in listed if e and not e.startswith(b"S ")}


# A job's id or name equal to a result the road reads, in forms the job walk above does not read: any indentation,
# a comment after it, a folded name, flow style. A heuristic of text, not a YAML reader (none is in the standard
# library): what it cannot see is a name built by an anchor or an alias, by a tag, or split across a flow mapping's
# lines, and a key in quotes of another kind than those below.
_TAKEN = r"(?P<n>road|checks|attack|approval)"
TAKEN_FORMS = (
    rf"(?m)^[ \t]*(?P<q>[\"']?){_TAKEN}(?P=q)[ \t]*:[ \t]*(?:#.*)?$",               # an id that opens a block
    rf"(?m)^[ \t]*(?:-[ \t]*)?name[ \t]*:[ \t]*(?P<q>[\"']?){_TAKEN}(?P=q)[ \t]*(?:#.*)?$",  # a name
    rf"(?m)^[ \t]*(?:-[ \t]*)?name[ \t]*:[ \t]*[>|][-+]?[ \t]*\n[ \t]+{_TAKEN}[ \t]*$",    # a folded name
    rf"[{{,][ \t]*(?P<q>[\"']?){_TAKEN}(?P=q)[ \t]*:[ \t]*\{{",                       # flow style: an id
    rf"[{{,][ \t]*name[ \t]*:[ \t]*(?P<q>[\"']?){_TAKEN}(?P=q)[ \t]*[,}}]",           # flow style: a name
)


def codeowners_reading(text, paths, folder):
    """{path: owned} as GitHub reads a code-owner file: each line's pattern matched by git's own matcher, in exact
    letter case (a path inside a matched folder is matched); the LAST matching line decides; a line with no owner
    gives the path to nobody."""
    lines = [l.split() for l in text.splitlines() if l.strip() and not l.startswith("#")]
    repo = os.path.join(folder, "matcher")
    if not os.path.isdir(os.path.join(repo, ".git")):
        os.makedirs(repo, exist_ok=True)
        git(repo, "init", "-q")
    owner = dict.fromkeys(paths, False)
    for words in lines:
        with open(os.path.join(repo, ".git", "info", "exclude"), "w", encoding="utf-8") as fh:
            fh.write(words[0] + "\n")
        done = subprocess.run(["git", "-C", repo, "-c", "core.ignorecase=false", "check-ignore", "--no-index", "--stdin", "-z"],
                              input=b"\0".join(os.fsencode(p) for p in paths), capture_output=True)
        for p in (os.fsdecode(x) for x in done.stdout.split(b"\0") if x):
            owner[p] = len(words) > 1
    return owner


def jobs_of(text):
    """The jobs of a workflow file: {id: its lines}, in order, from `jobs:` to the end."""
    found, current = {}, None
    body = text.split("\njobs:\n", 1)[1] if "\njobs:\n" in text else ""
    for line in body.split("\n"):
        head = re.match(r"  ([A-Za-z0-9_-]+):\s*$", line)
        if head:
            current = found.setdefault(head.group(1), [])
        elif current is not None and (line.startswith("    ") or not line.strip()):
            current.append(line)
        elif line.strip() and not line.startswith(" "):
            current = None
    return found


def job_key(lines, key):
    """A job's own `key: value` (at the job's indentation), or None."""
    for line in lines:
        found = re.match(rf"    {re.escape(key)}:\s*(.*)$", line)
        if found:
            return found.group(1).strip()
    return None


def job_name(lines):
    """What GitHub names a job's result: its `name`, unquoted, or else its id (the caller's)."""
    name = job_key(lines, "name")
    return name.strip("'\"") if name else None


def job_block(lines, key):
    """The lines of a job's own `key:` block, stripped."""
    out, inside = [], False
    for line in lines:
        if re.match(rf"    {re.escape(key)}:\s*$", line):
            inside = True
        elif inside and line.startswith("      "):
            out.append(line.strip())
        elif inside and line.strip():
            break
    return out


ACTIONS = {"actions/checkout": "11d5960a326750d5838078e36cf38b85af677262",
           "actions/setup-python": "a26af69be951a213d495a4c3e4e4022e16d87065",
           "actions/setup-node": "49933ea5288caeca8642d1e84afbd3f7d6820020"}
WALLS_OUT = ["!/sheets/", "!/exchange/founder-lane/", "!/exchange/sealed-lane/", "!*DOSSIER*", "!/crucible/ANSWERS*", "!.env*"]


def load_workflow(text):
    """#1114 (rule 2): a workflow file read as one tree, in exactly the constructs road.yml and checks.yml use today:
    block mappings and sequences indented by spaces; plain scalars, a trailing ` # comment` allowed; double-quoted
    scalars with no escape; `>` and `|` blocks with no chomping or indentation indicator (`|` with more-indented lines);
    flow sequences of plain scalars; the empty `{}`; comment lines. Refused, naming the line: a single-quoted scalar;
    any backslash in a double-quoted scalar; `>-`, `|-`, `|+` and any indentation indicator; a line of a block indented
    less than its first; a more-indented line of a `>` block; a line of spaces past a block's indentation; an empty
    plain scalar; `: ` inside a plain scalar; an indicator first in a plain scalar; a tab in indentation, a duplicated
    key, an anchor, an alias, a tag, a merge key; a flow mapping that is not empty, and nested flow; a document marker;
    a carriage return; any line it does not read. The trigger pin and the harness read this one parse."""
    lines = text.split("\n")

    def fail(i, why):
        raise AssertionError(f"the workflow reader refuses line {i + 1}, {why}: {lines[i]!r}")
    for i, line in enumerate(lines):
        if "\r" in line or line.rstrip() in ("---", "..."):
            fail(i, "a carriage return or a document marker")
        if "\t" in line[:len(line) - len(line.lstrip(" \t"))]:
            fail(i, "a tab in indentation")

    def skip(i):  # the next line that is neither blank nor a comment
        while i < len(lines) and (not lines[i].strip() or lines[i].lstrip().startswith("#")):
            i += 1
        return i
    indent = lambda i: len(lines[i]) - len(lines[i].lstrip(" "))  # noqa: E731

    def quoted(i, v):  # -> (the scalar, what follows it): double quotes, no backslash at all
        if v[0] != '"':
            fail(i, "a single-quoted scalar")
        end = v.find('"', 1)
        if "\\" in v[1:end if end > 0 else len(v)]:
            fail(i, "a backslash in a double-quoted scalar")
        if end < 0:
            fail(i, "an unclosed quote")
        return v[1:end], v[end + 1:]

    def scalar(i, v, flow=False):
        v = v.strip()
        if v[:1] in ("&", "*", "!"):
            fail(i, "an anchor, an alias or a tag")
        if v[:1] in ('"', "'"):
            if flow:
                fail(i, "a quoted scalar in a flow sequence")
            value, rest = quoted(i, v)
            if rest.strip() and not rest.strip().startswith("#"):
                fail(i, "text after a quoted scalar")
            return value
        v = re.split(r"(?:^|\s)#", v, maxsplit=1)[0].strip()
        if v.startswith("{"):
            if v != "{}" or flow:
                fail(i, "a flow mapping that is not empty, or nested flow")
            return {}
        if v.startswith("["):
            if flow or not v.endswith("]") or re.search(r"[\[\]{}&*!]", v[1:-1]):
                fail(i, "a flow sequence the reader does not read (nested flow, or not one line)")
            return [scalar(i, x, True) for x in v[1:-1].split(",")] if v[1:-1].strip() else []
        if re.search(r":(\s|$)", v) or re.match(r"$|[@`%|>,\]}]|[-?:](\s|$)", v):
            fail(i, "a plain scalar YAML does not read as written (empty, a `: ` in it, or an indicator first)")
        return v

    def key_of(i, content):
        if content[:1] in ('"', "'"):
            key, rest = quoted(i, content)
            if not rest.startswith(":"):
                fail(i, "a quoted key without its colon")
            return key, rest[1:]
        found = re.match(r"([A-Za-z0-9_.-]+|<<)\s*:(?:\s|$)(.*)", content)
        if not found:
            fail(i, "a line the reader does not read")
        if found.group(1) == "<<":
            fail(i, "a merge key")
        return found.group(1), found.group(2)

    def value(i, ind, rest):
        style = rest.strip()
        if style in (">", "|"):
            j, body = i + 1, []
            while j < len(lines) and (not lines[j].strip() or indent(j) > ind):
                body.append(lines[j]); j += 1
            if not any(b.strip() for b in body):
                fail(i, "an empty block scalar")
            k = next(len(b) - len(b.lstrip(" ")) for b in body if b.strip())  # YAML's: its first line's indentation
            for n, b in enumerate(body):  # what YAML reads otherwise than one join of the lines at k: refused
                at = len(b) - len(b.lstrip(" "))
                if at > k if not b.strip() else at < k or style == ">" and at > k:
                    fail(i + 1 + n, "a line of a block scalar indented less than its first line, a more-indented line "
                                    "of a `>` block, or a line of spaces past the block's indentation")
            while not body[-1].strip():
                body.pop()
            if style == ">" and any(not b.strip() for b in body):
                fail(i, "a blank line in a folded block")
            return (" " if style == ">" else "\n").join(b[k:] for b in body) + "\n", j
        if style[:1] in ("|", ">"):
            fail(i, "a block scalar header with a chomping or an indentation indicator, or a comment")
        if not re.split(r"(?:^|\s)#", style, maxsplit=1)[0].strip():
            j = skip(i + 1)
            if j < len(lines) and indent(j) > ind:
                return block(j, indent(j))
            return None, i + 1
        return scalar(i, style), i + 1

    def mapping(i, ind, first=None):
        out = {}
        while True:
            if first is None:
                i = skip(i)
                if i >= len(lines) or indent(i) < ind:
                    return out, i
                if indent(i) > ind:
                    fail(i, "an indentation the reader does not read")
                content = lines[i][ind:]
            else:
                content, first = first, None
            key, rest = key_of(i, content)
            if key in out:
                fail(i, f"a duplicated key {key!r}")
            out[key], i = value(i, ind, rest)

    def block(i, ind):
        if not lines[i][ind:].startswith("- "):
            return mapping(i, ind)
        out = []
        while True:
            i = skip(i)
            if i >= len(lines) or indent(i) < ind:
                return out, i
            if indent(i) > ind or not lines[i][ind:].startswith("- "):
                fail(i, "an indentation the reader does not read")
            content = lines[i][ind + 2:]
            if re.match(r"(\"[^\"]*\"|'[^']*'|[A-Za-z0-9_.-]+|<<)\s*:(\s|$)", content):
                item, i = mapping(i, ind + 2, content)
            else:
                item, i = scalar(i, content), i + 1
            out.append(item)
    i = skip(0)
    tree, i = mapping(i, 0) if i < len(lines) else ({}, i)
    if skip(i) < len(lines):
        fail(skip(i), "a line the reader does not read")
    return tree


# #1114 (rule 2): road.yml as one tree, closed. At each level the harness descends through, the keys that exist today,
# and who reads each: "harness" (it runs it, evaluates it, or holds its value: see `closed`), or the named Workflows pin.
# A key at a level that is not in this table, and a level that is not in it, fail before anything runs; a test holds
# the table to be exactly the file's keys.
H, TRIGGERS, TWIN = "harness", "pin: test_the_triggers_are_what_the_road_says_and_no_others", \
    "pin: test_the_approval_job_of_road_yml_is_the_attack_jobs_twin_and_runs_no_code_of_the_change"
ROAD_TABLE = {
    "": {"name": H, "on": TRIGGERS, "permissions": "pin: test_no_expression_is_written_into_a_script_and_the_workflows_own_token_is_none",
         "jobs": H},
    "on": {"pull_request_target": TRIGGERS},
    "on.pull_request_target": {"types": TRIGGERS, "branches": TRIGGERS},
    "permissions": {},
    "jobs": dict.fromkeys(("tier", "attack", "approval", "road"), H),
    "jobs.*": {**dict.fromkeys(("name", "needs", "if", "runs-on", "timeout-minutes", "outputs", "steps"), H), "permissions": TWIN},
    "jobs.*.permissions": dict.fromkeys(("contents", "statuses"), TWIN),
    "jobs.*.outputs": dict.fromkeys(("suite", "attack", "founder", "approval", "attack_after_merge", "run_attack", "run_approval"), H),
    "jobs.*.steps.*": dict.fromkeys(("name", "id", "uses", "with", "env", "run"), H),
    "jobs.*.steps.*.with": dict.fromkeys(("fetch-depth", "filter", "sparse-checkout", "persist-credentials", "python-version"), H),
    "jobs.*.steps.*.env": dict.fromkeys(("HEAD_SHA", "GH_TOKEN", "REPO", "ATTACK", "AFTER", "AUTHOR", "APPROVAL", "NEEDS"), H),
}
WITH_VALUES = {"fetch-depth": "0", "filter": "blob:none", "sparse-checkout": "road", "persist-credentials": "false",
               "python-version": "3.12"}  # the `with:` values the harness holds as written
HELD = {"needs": {"tier": None, "attack": "tier", "approval": "tier", "road": ["tier", "attack", "approval"]},
        "if": {"tier": None, "road": "always()"},  # the attack's and the approval's `if:` are evaluated
        "timeout-minutes": {"tier": "10", "attack": "5", "approval": "5", "road": "5"}}
NEEDS_JSON = "${{ toJSON(needs) }}"  # only as the whole value of NEEDS
LOOKUP = (r"github\.(?:event_name|repository|token|event(?:\.[\w-]+)+)|steps\.[\w-]+\.outputs\.[\w-]+"
          r"|needs\.tier\.outputs\.[\w-]+")


def levels(tree):
    """-> [(level, where, node)]: each mapping of road.yml the table speaks of, in the file's order."""
    out = [("", "the top", tree), ("on", "on", tree.get("on")), ("permissions", "permissions", tree.get("permissions")),
           ("jobs", "jobs", tree.get("jobs"))]
    out += [(f"on.{t}", f"on.{t}", node) for t, node in (tree.get("on") or {}).items()]
    for j, job in (tree.get("jobs") or {}).items():
        out.append(("jobs.*", f"jobs.{j}", job))
        out += [(f"jobs.*.{k}", f"jobs.{j}.{k}", job[k]) for k in ("permissions", "outputs") if isinstance(job, dict) and k in job]
        for n, step in enumerate((job or {}).get("steps") or []):
            out.append(("jobs.*.steps.*", f"jobs.{j}.steps[{n}]", step))
            out += [(f"jobs.*.steps.*.{k}", f"jobs.{j}.steps[{n}].{k}", step[k]) for k in ("with", "env")
                    if isinstance(step, dict) and k in step]
    return out


def expression(expr):
    """#1114 (rule 2): one expression in exactly the grammar road.yml uses today: a dotted lookup into
    `github.event_name`, `github.event.*`, `github.repository`, `github.token`, `steps.<id>.outputs.<k>` or
    `needs.tier.outputs.<k>`, alone or as `<lookup> == '<literal>'`. Anything else (`||`, `&&`, `!=`, a function, a
    literal alone) is refused. -> (lookup, literal or None)"""
    found = re.fullmatch(rf"\s*({LOOKUP})\s*(?:==\s*'([^']*)'\s*)?", expr)
    if not found:
        raise AssertionError(f"an expression outside the harness's grammar: {expr!r}")
    return found.group(1), found.group(2)


def evaluate(expr, ctx):
    """An expression's value: a lookup that finds nothing is empty, as GitHub's null; `==` compares strings without
    regard to letter case, as GitHub does."""
    lookup, literal = expression(expr)
    value = ctx
    for key in lookup.split("."):
        value = value.get(key) if isinstance(value, dict) else None
    value = "" if value is None else value
    return value if literal is None else str(value).lower() == literal.lower()


def text_of(value, ctx, key=""):
    """A value with each `${{ }}` in it evaluated, as GitHub writes it into a job's environment; `toJSON(needs)` only
    as the whole value of NEEDS."""
    if key == "NEEDS" and value == NEEDS_JSON:
        return json.dumps(ctx["needs"])
    shown_as = lambda v: ("true" if v else "false") if isinstance(v, bool) else str(v)  # noqa: E731
    return re.sub(r"\$\{\{(.*?)\}\}", lambda m: shown_as(evaluate(m.group(1), ctx)), value)


def expressions_in(value):
    return re.findall(r"\$\{\{(.*?)\}\}", value) if isinstance(value, str) else []


def closed(text):
    """#1114 (rule 2): road.yml read as one tree and refused before anything runs unless each key is in ROAD_TABLE at
    its level, each value the harness holds is as it holds it (the needs, `if:` but the two it evaluates, runs-on, the
    timeout, the actions pinned by commit id, the `with:` values), no `run:` holds `${{`, and every expression is in the
    harness's grammar (`expression`). -> the tree."""
    tree = load_workflow(text)
    for level, where, node in levels(tree):
        if level not in ROAD_TABLE or not isinstance(node, dict) and node is not None:
            raise AssertionError(f"`{where}`: a level the harness does not read, or not a mapping")
        other = [k for k in (node or {}) if k not in ROAD_TABLE[level]]
        if other:
            raise AssertionError(f"a key the harness does not read: {other}, at `{where}` (ROAD_TABLE[{level!r}])")
    jobs = tree["jobs"]
    held = {"name": tree.get("name") == "road", "steps": all(isinstance(j.get("steps"), list) for j in jobs.values()),
            "jobs": list(jobs) == ["tier", "attack", "approval", "road"],
            "needs": {j: job.get("needs") for j, job in jobs.items()} == HELD["needs"],
            "if": all(jobs[j].get("if") == v for j, v in HELD["if"].items()),
            "timeout-minutes": {j: job.get("timeout-minutes") for j, job in jobs.items()} == HELD["timeout-minutes"],
            "job": all((job.get("name"), job.get("runs-on")) == (j, "ubuntu-latest") for j, job in jobs.items())}
    for j, job in jobs.items():
        if j in ("attack", "approval"):
            expression(job.get("if") or "")
        for v in (job.get("outputs") or {}).values():
            [expression(e) for e in expressions_in(v)]
        for n, step in enumerate(job["steps"]):
            where = f"jobs.{j}.steps[{n}] ({step.get('name') or step.get('uses') or step.get('id')})"
            if "${{" in str(step.get("run", "")):
                raise AssertionError(f"a `run:` holds an expression, which GitHub writes into the script: {where}")
            for k, v in (step.get("env") or {}).items():
                if not (k == "NEEDS" and v == NEEDS_JSON):
                    [expression(e) for e in expressions_in(v)]
            uses = step.get("uses", "").split("@")
            held["uses"] = held.get("uses", True) and (("uses" in step) != ("run" in step)) and (
                "uses" not in step or ACTIONS.get(uses[0]) == uses[-1] and uses[0] in ("actions/checkout", "actions/setup-python"))
            held["with"] = held.get("with", True) and all(WITH_VALUES.get(k) == v for k, v in (step.get("with") or {}).items())
    if not all(held.values()):
        raise AssertionError(f"a value the harness holds is not as it holds it: {[k for k, v in held.items() if not v]}")
    return tree


def exactly_its_keys(text):
    """#1114 (rule 2): the table of road.yml's keys at every level equals the file's: a key the file adds fails in
    `closed`, a key the table names that the file lacks fails here."""
    tree = closed(text)
    in_file = {(level, k) for level, _where, node in levels(tree) for k in (node or {})}
    table = {(level, k) for level, keys in ROAD_TABLE.items() for k in keys}
    if in_file != table or {level for level, _w, _n in levels(tree)} != set(ROAD_TABLE):
        raise AssertionError(f"ROAD_TABLE is not road.yml's keys: the table alone {sorted(table - in_file)}, the file "
                             f"alone {sorted(in_file - table)}")
    return tree


FAKE_GH = '''import json, os, re, sys
args = sys.argv[1:]
with open(os.environ["FAKE_GH_LOG"], "a", encoding="utf-8") as fh:
    fh.write(json.dumps(args) + "\\n")
found = len(args) == 2 and args[0] == "api" and re.fullmatch(
    r"repos/o/r/(pulls/[0-9]+|commits/[0-9a-f]{40}/statuses)(?:[?]per_page=100)?", args[1])
name = found and os.path.join(os.environ["FAKE_GH_DIR"], found.group(1).replace("/", "-") + ".json")
if not found or ("/statuses" in found.group(1)) != args[1].endswith("?per_page=100") or not os.path.exists(name):
    sys.exit(1)  # a write, any flag, any other path, or a record not served
with open(name, encoding="utf-8") as fh:
    sys.stdout.write(fh.read())
'''
PLANTED = 'import os\nwith open(os.environ["FAKE_GH_LOG"], "a") as fh:\n    fh.write("PLANTED\\n")\n'
# #1114 (rule 2, H6): a step's environment is these and the step's own `env:`, evaluated; nothing else is inherited.
STEP_ENV = ("PATH", "HOME", "RUNNER_TEMP", "GITHUB_OUTPUT", "GITHUB_STEP_SUMMARY", "LANG", "FAKE_GH_DIR", "FAKE_GH_LOG")
BASH_OWN = ("OLDPWD", "PWD", "SHLVL")  # the three bash itself exports (its builtin `export -p` lists them)


def step_path(gh_dir):
    """A step's PATH: the harness's `gh` first, then the folders of the `python3` (the test's own interpreter), `git`
    and `bash` the test runs."""
    folders = [gh_dir, os.path.dirname(sys.executable), os.path.dirname(shutil.which("git")), os.path.dirname(shutil.which("bash"))]
    return os.pathsep.join(dict.fromkeys(folders))


# #1114 (H10): a tree holding a twin, a Unicode form, a control character or a name outside portable Unicode is built
# with git's plumbing alone, never through a work tree: this disk may fold letter case and compose Unicode.
PLUMB = ("-c", "core.ignorecase=false", "-c", "core.precomposeunicode=false")


def plumbing(repo, *args, data=None):
    return subprocess.run(["git", "-C", repo, *PLUMB, "-c", "user.name=t", "-c", "user.email=t@example.edu", *args],
                          input=data, capture_output=True, check=True, env=own_env()).stdout


def plumb(repo, parent, files, message="a commit"):
    """A commit whose tree is `parent`'s (None: none) with `files` ({name: text, or None to delete it}) put at their
    exact names, built by `git hash-object -w`, `git mktree` and `git commit-tree` only. -> the commit."""
    entries = {}
    if parent:
        for e in plumbing(repo, "ls-tree", "-r", "-z", "--full-tree", parent).split(b"\0"):
            if e:
                meta, name = e.split(b"\t", 1)
                entries[name] = meta
    for name, text in files.items():
        key = os.fsencode(name)
        if text is None:
            del entries[key]
        else:
            entries[key] = b"100644 blob " + plumbing(repo, "hash-object", "-w", "--stdin", data=text.encode()).strip()

    def tree(items):  # {path below this folder: meta} -> the folder's tree id
        here, below = [], {}
        for name, meta in items.items():
            top, _, rest = name.partition(b"/")
            if rest:
                below.setdefault(top, {})[rest] = meta
            else:
                here.append(meta + b"\t" + name)
        here += [b"040000 tree " + tree(sub) + b"\t" + top for top, sub in below.items()]
        return plumbing(repo, "mktree", "-z", data=b"".join(e + b"\0" for e in here)).strip()
    return plumbing(repo, "commit-tree", tree(entries).decode(), *(["-p", parent] if parent else []), "-m", message).decode().strip()


def names_in(repo, commit):
    """The exact byte names a commit's tree holds (H10's control)."""
    return set(plumbing(repo, "ls-tree", "-r", "-z", "--name-only", commit).split(b"\0")) - {b""}


class Workflows(Tmp):
    """Workflow files are read as text (the standard library has no YAML reader) and held to what the road
    rests on."""

    def test_runner_guest_admission_and_fixture_provisioning(self):
        callee = workflow("runner-guest-jobs.yml")
        triggers = callee.split("\non:\n", 1)[1].split("\n\n", 1)[0]
        self.assertEqual(re.findall(r"^  (\w+):", triggers, re.M), ["workflow_call"])
        self.assertIn("      installation_config_sha256:\n", triggers)
        self.assertNotIn("secrets:", triggers)
        jobs = re.split(r"^  ([a-z][\w-]*):\n", callee.split("\njobs:\n", 1)[1], flags=re.M)
        self.assertEqual(jobs[1::2], ["admission", "suite", "fixed"])
        admission, suite_job, fixed = jobs[2::2]
        self.assertIn("    runs-on: ubuntu-latest\n", admission)
        self.assertNotIn("      - uses:", admission)
        for job in (suite_job, fixed):
            self.assertIn("    needs: admission\n", job)
            self.assertIn("    runs-on: {group: platform-isolated, labels: platform-guest}\n", job)
            self.assertIn("      BRIDGE_CONFIG_SHA256: ${{ needs.admission.outputs.installation_config_sha256 }}", job)
        self.assertIn("        with: &checkout\n          ref: ${{ needs.admission.outputs.sha }}\n", suite_job)
        self.assertIn("        with: *checkout\n", fixed)
        self.assertEqual(callee.count("group: platform-isolated"), 2)

        provisioning = workflow("runner-fixture-provision.yml")
        self.assertEqual(provisioning.split('\n"on":\n', 1)[1].split("\n\n", 1)[0].splitlines(),
                         ["  push:", "    branches: [main]", "    paths:",
                          "      - .github/workflows/runner-fixture-provision.yml",
                          "      - 'road/runner/guest-fixture/**'"])
        self.assertEqual(re.findall(r"^    runs-on: (.+)$", provisioning, re.M), ["ubuntu-24.04-arm"])
        for guard in ("github.event_name == 'push'", "github.repository == 'librationhq/platform'",
                      "github.event.repository.private", "github.ref == 'refs/heads/main'", "github.ref_protected"):
            self.assertIn(guard, provisioning)
        self.assertIn("          ref: ${{ github.sha }}\n", provisioning)
        self.assertIn("            /road/runner/guest-fixture/\n", provisioning)
        self.assertIn("          persist-credentials: false\n", provisioning)
        self.assertIn('checksum=$(/usr/bin/sha256sum "$work/release/guest-fixture-arm64.tar.gz")', provisioning)
        self.assertIn('[[ "$bundle_sha" =~ ^[0-9a-f]{64}$ ]]', provisioning)
        self.assertIn('/usr/bin/cmp -s "$work/release/SHA256SUMS"', provisioning)
        self.assertIn("${{ steps.bundle.outputs.bundle_sha256 }}", provisioning)
        for text in (callee, provisioning):
            self.assertIn("\npermissions: {}\n", text)
        self.assertEqual(re.findall(r"^ +uses: (.+)$", callee, re.M),
                         [f"actions/checkout@{ACTIONS['actions/checkout']}"] * 2)
        self.assertEqual(re.findall(r"^ +uses: (.+)$", provisioning, re.M),
                         [f"actions/checkout@{ACTIONS['actions/checkout']}",
                          "actions/upload-artifact@ea165f8d65b6e75b540449e92b4886f43607fa02"])

        for witness in ("runner/test_watch_route.py", "runner/guest-fixture/provision/test_provision.py"):
            result = subprocess.run([sys.executable, os.path.join(HERE, witness)], capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_runner_product_guest_build_waits_for_exact_selection(self):
        text = workflow("runner-guest-image.yml")
        trigger = text.split('\n"on":\n', 1)[1].split("\n\n", 1)[0]
        self.assertEqual(trigger.splitlines(), ["  push:", "    branches: [main]", "    paths:",
                                                "      - road/runner/guest-image/selection.json"])
        self.assertEqual(re.findall(r"^permissions: (.+)$", text, re.M), ["{}"])
        jobs = text.split("\njobs:\n", 1)[1]
        self.assertEqual(re.findall(r"^  ([\w-]+):$", jobs, re.M), ["protected-arm64-image"])
        header = jobs.split("\n    steps:\n", 1)[0]
        self.assertIn("    if: ${{ github.event_name == 'push' && github.repository == 'librationhq/platform' && "
                      "github.event.repository.private && github.ref == 'refs/heads/main' && github.ref_protected }}",
                      header.splitlines())
        self.assertEqual(re.findall(r"^    runs-on: (.+)$", jobs, re.M), ["ubuntu-26.04-arm"])
        self.assertEqual(re.findall(r"^    permissions:\n((?:      [^\n]+\n)+)", jobs, re.M),
                         ["      contents: read\n"])
        self.assertIn("          ref: ${{ github.sha }}\n", jobs)
        self.assertIn("          persist-credentials: false\n", jobs)

    def test_every_action_is_named_by_a_commit_id(self):
        for name in ("road.yml", "checks.yml"):
            text = workflow(name)
            used = [line.split("uses:", 1)[1].strip() for line in text.split("\n") if re.match(r"\s*(- )?uses:", line)]
            self.assertTrue(used, name)
            for use in used:
                found = re.fullmatch(r"([\w./-]+)@([0-9a-f]{40})  # v\d+\.\d+\.\d+", use)
                self.assertTrue(found, f"{name}: {use}")
                self.assertEqual(ACTIONS.get(found.group(1)), found.group(2), f"{name}: {use}")
            self.assertEqual(len(used), text.count("uses:") - text.count("statuses:"), name)  # none was passed over

    def test_no_expression_is_written_into_a_script_and_the_workflows_own_token_is_none(self):
        for name, scripts in (("road.yml", 7), ("checks.yml", 14)):
            text = workflow(name)
            runs = [run_of(step) for step in steps(text)]
            self.assertEqual(sum(1 for r in runs if r), scripts, name)
            self.assertEqual(sum(1 for r in runs if r), len(re.findall(r"^ +(?:- )?run:", text, re.M)), name)  # every script was read
            self.assertEqual([r for r in runs if "${{" in r], [], name)
            self.assertEqual(len(re.findall(r"^permissions: \{\}$", text, re.M)), 1, name)
            for script in runs:  # a shell variable is always inside double quotes
                self.assertNotIn("$", re.sub(r'"[^"]*"', "", script), script)

    def test_the_approval_job_of_road_yml_is_the_attack_jobs_twin_and_runs_no_code_of_the_change(self):
        """#959: the pins of road.yml as it now is: four jobs; the new one has exactly the attack job's permissions and
        steps but its name and verb; it checks out main's road/ only, keeps no credential, fetches nothing of the head."""
        text = workflow("road.yml")
        found = jobs_of(text)
        self.assertEqual(list(found), ["tier", "attack", "approval", "road"])
        self.assertEqual({j: job_name(lines) for j, lines in found.items()}, {j: j for j in found})
        attack, approve = found["attack"], found["approval"]
        self.assertEqual(job_key(approve, "needs"), "tier")
        self.assertEqual(job_key(approve, "if"), "needs.tier.outputs.run_approval == 'true'")
        self.assertEqual(job_key(found["road"], "needs"), "[tier, attack, approval]")
        self.assertEqual(job_key(found["road"], "if"), "always()")
        self.assertEqual(job_block(approve, "permissions"), job_block(attack, "permissions"))
        self.assertEqual(job_block(approve, "permissions"), ["contents: read", "statuses: read"])
        self.assertEqual([job_block(lines, "permissions") for lines in (found["tier"], found["road"])], [["contents: read"]] * 2)
        mine, theirs = steps("\n".join(approve)), steps("\n".join(attack))
        self.assertEqual(len(mine), len(theirs))
        self.assertEqual(mine[:3], theirs[:3])                      # main's programs, Python, the statuses: the same lines
        self.assertEqual(mine[3][1:3], ["        env:", "          APPROVAL: ${{ needs.tier.outputs.approval }}"])
        self.assertEqual(mine[3][3:5], theirs[3][4:6])               # the head and the author as the attack job takes them
        self.assertEqual(" ".join(run_of(mine[3]).split()), 'python3 road/decide.py approval --approval "$APPROVAL" '
                         '--statuses "$RUNNER_TEMP/statuses.json" --head "$HEAD_SHA" --author "$AUTHOR"')
        checkout = [step for step in mine if any("uses: actions/checkout@" in line for line in step)]
        self.assertEqual(len(checkout), 1)
        self.assertEqual([line.strip() for line in checkout[0][2:] if line.strip()],
                         ["with:", "sparse-checkout: road", "persist-credentials: false"])
        self.assertFalse([line for line in approve if re.search(r"\b(ref|repository|token|fetch-depth|filter):", line)])
        self.assertNotIn("git fetch", "\n".join(approve))
        for key in ("approval", "run_approval"):
            self.assertIn(f"      {key}: ${{{{ steps.plan.outputs.{key} }}}}", found["tier"])
        verbs = re.findall(r"python3 road/decide\.py (\w+)", text)
        self.assertEqual(verbs, ["plan", "attack", "approval", "verdict"])
        self.assertIn("run: python3 road/decide.py verdict --jobs attack,approval", text)

    def test_no_other_workflow_makes_a_result_named_road_checks_attack_or_approval_or_sets_a_status(self):
        """The census of every workflow file: a job's id and its name (what GitHub names its result) may be `road`,
        `checks`, `attack` or `approval` in road.yml and checks.yml only; a name built at run time passes only when a
        written part of it holds a character none of those four holds; and no workflow's token may write a commit
        status (`attack` and `approval` are statuses), so every file names its permissions and none grants that.
        What it cannot see: a token from a secret that a workflow's own code uses, and a name or a permission that a
        file spells in a YAML form other than the plain one these files keep."""
        taken = {"road", "checks", "attack", "approval"}

        def census(text):
            """-> (the taken names it makes, the names built at run time that might read as one, [problems])."""
            made, unsure, problems = set(), [], []
            for job, lines in jobs_of(text).items():
                for word in {job, job_name(lines) or job}:
                    if "${{" in word:
                        if not set("".join(re.split(r"\$\{\{.*?\}\}", word))) - set("".join(taken)):
                            unsure.append(word)
                    elif word in taken:
                        made.add(word)
            for form in TAKEN_FORMS:  # the forms of YAML the walk above does not read (line B's census, f1)
                made |= {m.group("n") for m in re.finditer(form, text)}
            if not re.search(r"(?m)^permissions:", text):
                problems.append("no permissions of its own: the token gets the repository's default")
            if re.search(r"(?m)^\s*statuses:\s*write|write-all|^permissions:\s*write", text):
                problems.append("a token that may write a commit status")
            if re.search(r"(?m)^\s*checks:\s*write", text):  # a check run named like a required check (the attack, A2)
                problems.append("a token that may write a check run")
            return made, unsure, problems
        folder = os.path.join(ROOT, ".github", "workflows")
        files = sorted(n for n in os.listdir(folder) if n.endswith((".yml", ".yaml")))
        self.assertIn("road.yml", files); self.assertIn("checks.yml", files); self.assertGreater(len(files), 2)
        for name in files:
            with open(os.path.join(folder, name), encoding="utf-8") as fh:
                made, unsure, problems = census(fh.read())
            with self.subTest(workflow=name):
                self.assertEqual(made, {"road.yml": {"road", "attack", "approval"}, "checks.yml": {"checks"}}.get(name, set()))
                self.assertEqual((unsure, problems), ([], []))
        # the census sees what it is for
        head = "permissions: {}\njobs:\n"
        for bad, want in ((head + "  road:\n    runs-on: x\n", ({"road"}, [], [])),
                          (head + "  x:\n    name: approval\n", ({"approval"}, [], [])),
                          (head + "  x:\n    name: 'attack'\n", ({"attack"}, [], [])),
                          (head + "  x:\n    name: ${{ 'ro' }}ad\n", (set(), ["${{ 'ro' }}ad"], [])),
                          ("jobs:\n  x:\n    name: y\n", (set(), [], ["no permissions of its own: the token gets the repository's default"])),
                          ("permissions:\n  statuses: write\njobs:\n  x:\n    name: y\n",
                           (set(), [], ["a token that may write a commit status"])),
                          (head + "  x:\n    permissions: write-all\n", (set(), [], ["a token that may write a commit status"])),
                          (head + "  x:\n    permissions:\n      checks: write\n", (set(), [], ["a token that may write a check run"])),
                          ("permissions:\n  checks: write\njobs:\n  x:\n    name: y\n", (set(), [], ["a token that may write a check run"])),
                          (head + "  x:\n    permissions:\n      checks: read\n", (set(), [], [])),
                          # line B's forms: four blanks, a comment after the id or the name, a folded name, flow style
                          (head + "    road:\n        runs-on: x\n", ({"road"}, [], [])),
                          (head + "  road:   # the linter\n    runs-on: x\n", ({"road"}, [], [])),
                          (head + "  x:\n    name: road # the linter\n", ({"road"}, [], [])),
                          (head + "  x:\n    name: >-\n      road\n", ({"road"}, [], [])),
                          ("permissions: {}\njobs: {x: {name: checks, runs-on: y}}\n", ({"checks"}, [], [])),
                          ("permissions: {}\njobs: {attack: {runs-on: y}}\n", ({"attack"}, [], [])),
                          (head + "  x:\n    outputs:\n      approval: ${{ y }}\n", (set(), [], []))):
            self.assertEqual(census(bad), want, bad)

    def test_where_the_changes_code_runs_no_checkout_keeps_its_credentials(self):
        checkouts = [step for step in steps(workflow("checks.yml")) if any("uses: actions/checkout@" in line for line in step)]
        self.assertEqual(len(checkouts), 7)
        for step in checkouts:
            self.assertEqual([line.strip() for line in step].count("persist-credentials: false"), 1, step[0])
            refs = [line.strip() for line in step if re.match(r" +(ref|repository|token):", line)]
            self.assertEqual(refs, ["ref: ${{ steps.fast_base.outputs.sha }}"]
                             if step[0] == "      - name: The base's test source" else [], step[0])
        self.assertNotIn("github.token", workflow("checks.yml")); self.assertNotIn("GH_TOKEN", workflow("checks.yml"))

    def test_the_triggers_are_what_the_road_says_and_no_others(self):
        # read through the one parse the harness reads (#1114, H7; W51): a trigger written after a blank line is read,
        # and a duplicated or quoted second `on` is refused (the reader's own test, TheReader)
        triggers = lambda text: load_workflow(text)["on"]  # noqa: E731
        self.assertEqual(triggers("name: x\non:\n  pull_request:\n\n  # a comment\n  push:\n\npermissions: {}\n"),
                         {"pull_request": None, "push": None})
        # an edit of the pull request's title or description starts `road` again: the maker's way to have it judge
        # again after the verdict (the agents may not re-run a job); `checks` keeps GitHub's default types
        self.assertEqual(triggers(workflow("road.yml")), {"pull_request_target": {"types": ["opened", "synchronize", "reopened", "edited"],
                                                                                  "branches": ["main"]}})
        self.assertNotIn("types:", workflow("checks.yml"))
        self.assertEqual(triggers(workflow("checks.yml")), {"pull_request": {"branches": ["main"]}, "merge_group": None,
                                                            "push": {"branches": ["main"]}})
        for name in ("road.yml", "checks.yml"):
            text = workflow(name)
            self.assertEqual(len(re.findall(r"^on:$", text, re.M)), 1, name)
            for word in ("EXPERIMENT", "reform/", "pull_request_target" if name == "checks.yml" else "merge_group"):
                self.assertNotIn(word, "\n".join(l for l in text.split("\n") if not l.lstrip().startswith("#")), name)
        with open(os.path.join(HERE, "decide.py"), encoding="utf-8") as fh:
            self.assertNotIn("EXPERIMENT", fh.read())

    def test_the_table_of_road_yml_is_exactly_its_keys(self):
        """#1114 (H7; W50): each key road.yml holds, at each level, is in ROAD_TABLE with who reads it, and the table
        names no key the file lacks: an edit that adds a key fails until the table says who reads it."""
        exactly_its_keys(workflow("road.yml"))
        for who in {w for keys in ROAD_TABLE.values() for w in keys.values()} - {H}:  # each named pin exists
            self.assertTrue(hasattr(Workflows, who.split("pin: ", 1)[1]), who)

    def test_the_workflows_hand_the_programs_what_the_cures_need(self):
        road = {step[0].split("name:", 1)[-1].strip(): step for step in steps(workflow("road.yml"))}
        checks = {step[0].split("name:", 1)[-1].strip(): step for step in steps(workflow("checks.yml"))}
        # trust at main's tip: under pull_request_target the checkout IS main's tip, and the base is that checkout
        self.assertEqual(run_of(road["What this change needs"]),
                         'python3 road/decide.py plan --event pull_request_target --base HEAD --head "$HEAD_SHA"')
        self.assertIn("--base \"$BASE\" --head HEAD --tree .", run_of(checks["What this change needs"]))
        self.assertIn("          BASE: ${{ github.event_name == 'pull_request' && 'HEAD^1' || github.event.merge_group.base_sha "
                      "|| github.event.before }}", checks["What this change needs"])
        for line in ("          fetch-depth: 0", "          filter: blob:none"):  # trust needs main's whole history, by names
            self.assertIn(line, road["Main's programs and main's history, names only"])
            self.assertIn(line, checks["This commit's road/, its test files, and the history by names only"])
        # the author reaches the attack job through the environment, quoted
        self.assertIn("          AUTHOR: ${{ github.event.pull_request.user.login }}", road["Has the attack passed?"])
        self.assertIn('--head "$HEAD_SHA" --author "$AUTHOR"', run_of(road["Has the attack passed?"]))
        # the tier job of checks.yml holds road/ and the test files tier.py reads, and no walled path
        tier_step = checks["This commit's road/, its test files, and the history by names only"]
        self.assertEqual(block(tier_step, "sparse-checkout"), ["/road/", "/packages/*/tests/**/*.py", "/web/src/**/*.test.*"] + WALLS_OUT)
        self.assertIn("          sparse-checkout-cone-mode: false", tier_step)

    def test_one_sparse_list_the_scripts_and_the_three_jobs_that_run_the_changes_code(self):
        listed = the_sparse_list()
        self.assertEqual(listed, ["/*"] + WALLS_OUT)
        blocks = [block(step, "sparse-checkout") for step in steps(workflow("checks.yml"))]
        whole = [b for b in blocks if b and b[0] == "/*"]
        self.assertEqual(whole, [listed] * 3)
        self.assertEqual(sum(1 for b in blocks if b), 5)  # includes the tier and fast jobs' narrow checkouts
        for step in steps(workflow("checks.yml")):
            if block(step, "sparse-checkout"):
                self.assertIn("sparse-checkout-cone-mode: false", [line.strip() for line in step], step[0])

    def test_the_fast_job_checks_out_only_eligible_test_sources_at_its_exact_base(self):
        named = {step[0].split("name:", 1)[-1].strip(): step for step in steps(workflow("checks.yml"))}
        resolver = named["Resolve the base of the fast checks"]
        snapshot = named["The base's test source"]
        check = named["The fast checks"]
        order = list(named)
        self.assertLess(order.index("Its history, names only"), order.index("Resolve the base of the fast checks"))
        self.assertLess(order.index("Resolve the base of the fast checks"), order.index("The base's test source"))
        self.assertLess(order.index("The base's test source"), order.index("Install toolchain"))
        self.assertIn('git -C history merge-base "$BASE" HEAD >> "$GITHUB_OUTPUT"', run_of(resolver))
        self.assertIn("          BASE_SHA: ${{ steps.fast_base.outputs.sha }}", check)
        self.assertIn('--base "$BASE_SHA" --base-tests base-tests', run_of(check))
        patterns = block(snapshot, "sparse-checkout")
        self.assertEqual(patterns, ["/packages/spine/tests/test*.py", "!/packages/spine/tests/test*.py/"]
                         + WALLS_OUT + ["!*[Dd][Oo][Ss][Ss][Ii][Ee][Rr]*"])
        allowed = ["packages/spine/tests/testReceipt.py", "packages/spine/tests/test_receipt.py"]
        omitted = ["packages/spine/tests/test_dossier.py", "packages/spine/tests/test_DOSSIER.py",
                   "packages/spine/tests/test_nested.py/other.py", "packages/spine/tests/helper.py",
                   "packages/spine/tests/.env.example", "packages/elsewhere/tests/test_one.py", "sheets/note.md"]
        self.assertEqual(kept_by_git(os.path.join(self.dir, "base-sparse"), patterns, allowed + omitted), set(allowed))

    def test_the_list_leaves_out_exactly_the_walled_names(self):
        """Git's own sparse code, twenty names in exact letter case: out of the work tree exactly when
        the path map classes the name WALL-FOUNDER (one of his folder names BELOW the root is no wall, and stays
        in). And what the tier job's list keeps."""
        walled = ["sheets/a.md", "sheets/deep/b.txt", "exchange/founder-lane/q.md", "exchange/sealed-lane/x/y.md",
                  "evidence/MY_DOSSIER_2.md", "a/b/DOSSIER/c.txt", "crucible/ANSWERS_1.md", "crucible/ANSWERS/deep/x",
                  ".env", "web/.env.local", ".envrc", "infra/.env-prod/key"]
        plain = ["web/src/sheets/a.ts", "sheets.md", "exchange/other-lane/x.md", "crucible/boot.sh", "docs/env.md",
                 "web/env.local", "evals/x.env", "road/tier.py"]
        m = tier.load_map()
        his = lambda name: tier.classify(name, m)[0] == "WALL-FOUNDER"  # noqa: E731
        self.assertEqual((len(walled + plain), [n for n in walled if not his(n)], [n for n in plain if his(n)]), (20, [], []))
        self.assertEqual(kept_by_git(os.path.join(self.dir, "a"), the_sparse_list(), walled + plain), set(plain))
        tier_list = block([s for s in steps(workflow("checks.yml")) if "its test files" in s[0]][0], "sparse-checkout")
        names = ["road/tier.py", "road/x/y.toml", "packages/spine/tests/test_a.py", "packages/spine/tests/deep/conftest.py",
                 "web/src/ReportPage.test.tsx", "web/src/console/a.test.ts",
                 "packages/spine/tests/golden/big.json", "packages/spine/walk.py", "web/src/main.tsx", "README.md", "evals/run_evals.py",
                 "packages/spine/tests/.env.py", "packages/spine/tests/test_DOSSIER.py", "web/src/.env.test.ts", "sheets/a.test.md"]
        self.assertEqual(kept_by_git(os.path.join(self.dir, "b"), tier_list, names), set(names[:6]))
        found = tier.read_tests(os.path.join(self.dir, "b"), tier.load_map())  # what tier.py walks is what was kept
        self.assertEqual(sorted(found), sorted(names[2:6]))

    def test_the_clone_script_leaves_a_walled_file_out_and_a_plain_file_in(self):
        origin, script = os.path.join(self.dir, "origin"), os.path.join(HERE, "clone-for-agents")
        for name in ("README.md", "road/requirements.txt", "sheets/a.md", "web/.env.local", "x/THE_DOSSIER.md"):
            put(origin, name, f"the words of {name}\n")
        git(origin, "init", "-q", "-b", "main"); git(origin, "add", "-A"); git(origin, "commit", "-qm", "one")
        git(origin, "config", "uploadpack.allowFilter", "true")
        first = os.path.join(self.dir, "first")
        git(self.dir, "clone", "-q", "file://" + origin, first)
        run = lambda cwd, *args: subprocess.run(["sh", script, *args], cwd=cwd, capture_output=True, text=True,  # noqa: E731
                                                env=own_env())
        made = os.path.join(self.dir, "made")
        done = run(first, made)                                    # from inside any clone: the same origin address
        self.assertEqual((done.returncode, done.stderr), (0, ""))
        files = lambda top: sorted(os.path.relpath(os.path.join(d, n), top) for d, _s, ns in os.walk(top)  # noqa: E731
                                   if ".git" not in d.split(os.sep) for n in ns)
        self.assertEqual(files(made), ["README.md", "road/requirements.txt"])
        self.assertEqual(git(made, "config", "--get", "remote.origin.url"), "file://" + origin)
        self.assertEqual(git(made, "status", "--porcelain"), "")   # on the default branch, nothing reads as changed
        self.assertEqual(git(made, "symbolic-ref", "--short", "HEAD"), "main")
        with open(os.path.join(made, ".git", "info", "sparse-checkout"), encoding="utf-8") as fh:
            self.assertEqual(fh.read().split("\n"), the_sparse_list() + [""])
        self.assertEqual(git(made, "config", "--get", "core.sparseCheckoutCone"), "false")
        absent = [l[1:] for l in git(made, "rev-list", "--objects", "--missing=print", "HEAD").split("\n") if l.startswith("?")]
        walled = [git(origin, "rev-parse", "HEAD:" + n) for n in ("sheets/a.md", "web/.env.local", "x/THE_DOSSIER.md")]
        self.assertEqual(sorted(absent), sorted(walled))           # their contents were not downloaded by this clone
        self.assertNotEqual(subprocess.run(["git", "-C", made, "config", "--get", "remote.origin.pushurl"],
                                           capture_output=True, env=own_env()).returncode, 0)  # pushing is left as it is
        for line in ("  python3.14 -m venv .venv", "  .venv/bin/pip install -r road/requirements.txt", "  (cd web && npm ci)",
                     '  PATH="$PWD/.venv/bin:$PATH" road/check-fast'):
            self.assertIn(line, done.stdout.split("\n"))
        put(made, ".venv/x", "the toolchain\n")
        self.assertEqual(git(made, "status", "--porcelain"), "")   # the toolchain's folder is never part of a change
        again = run(first, made)                                   # an existing folder is refused, and not touched
        self.assertEqual(again.returncode, 1); self.assertIn("exists already", again.stderr)
        self.assertEqual(files(made), [".venv/x", "README.md", "road/requirements.txt"])
        here = os.path.join(self.dir, "here")                      # the second form, in a clone made with --no-checkout
        git(self.dir, "clone", "-q", "--filter=blob:none", "--no-checkout", "file://" + origin, here)
        self.assertEqual(run(here, "--here").returncode, 0)
        self.assertEqual(files(here), ["README.md", "road/requirements.txt"])
        self.assertEqual(run(here, "--here").returncode, 1)        # a clone that has a checkout is refused
        for bad in ((), ("--help",), ("a", "b"), ("--here", "x")):
            self.assertEqual(run(first, *bad).returncode, 1, bad)
        self.assertEqual(sorted(os.listdir(self.dir)), ["first", "here", "made", "origin"])

    def test_a_first_clone_on_a_new_machine_gets_the_script_as_its_header_says(self):
        """The script's header gives the one command; it is taken from the header and run as written."""
        with open(os.path.join(HERE, "clone-for-agents"), encoding="utf-8") as fh:
            script = fh.read()
        header = " ".join(line[1:].strip() for line in script.split("\n") if line.startswith("#"))
        command = "git show origin/HEAD:road/clone-for-agents > ../clone-for-agents"
        self.assertIn(f"`{command}`", header)
        self.assertIn("`sh ../clone-for-agents --here`", header)
        origin, new = os.path.join(self.dir, "origin"), os.path.join(self.dir, "machine", "new")
        put(origin, "road/clone-for-agents", script); put(origin, "README.md", "plain\n"); put(origin, "sheets/a.md", "his\n")
        git(origin, "init", "-q", "-b", "main"); git(origin, "add", "-A"); git(origin, "commit", "-qm", "one")
        git(origin, "config", "uploadpack.allowFilter", "true")
        os.makedirs(os.path.dirname(new))
        git(self.dir, "clone", "-q", "--filter=blob:none", "--no-checkout", "file://" + origin, new)
        for line in (command, "sh ../clone-for-agents --here"):
            done = subprocess.run(["sh", "-c", line], cwd=new, capture_output=True, text=True, env=own_env())
            self.assertEqual(done.returncode, 0, line + ": " + done.stderr)
        with open(os.path.join(self.dir, "machine", "clone-for-agents"), encoding="utf-8") as fh:
            self.assertEqual(fh.read(), script)                    # the script itself, byte for byte
        self.assertEqual(sorted(n for n in os.listdir(new) if n != ".git"), ["README.md", "road"])  # and no walled folder

    def test_the_clone_script_test_passes_under_a_session_that_forbids_lazy_fetches(self):
        """A session may run the fast checks with GIT_NO_LAZY_FETCH set (so that no git command of its own fetches
        a walled file). The test above makes its own partial clone; run as a process of its own with the variable
        set in the surrounding environment, it must pass all the same."""
        done = subprocess.run([sys.executable, "-I", "-B", os.path.abspath(__file__),
                               "Workflows.test_the_clone_script_leaves_a_walled_file_out_and_a_plain_file_in"],
                              capture_output=True, text=True, env=dict(os.environ, GIT_NO_LAZY_FETCH="1"))
        self.assertEqual(done.returncode, 0, done.stderr[-1500:])
        self.assertIn("Ran 1 test", done.stderr)
        self.assertNotIn("GIT_NO_LAZY_FETCH", own_env())
        os.environ["GIT_NO_LAZY_FETCH"] = "1"   # and the helper drops it whatever its value
        self.addCleanup(os.environ.pop, "GIT_NO_LAZY_FETCH", None)
        self.assertNotIn("GIT_NO_LAZY_FETCH", own_env())

    def test_the_toolchains_pins_have_one_home(self):
        with open(os.path.join(ROOT, "packages", "spine", "pyproject.toml"), "rb") as fh:
            project = tomllib.load(fh)["project"]
        declared = set(project["dependencies"] + project["optional-dependencies"]["test"])
        self.assertTrue(declared)
        with open(os.path.join(HERE, "requirements.txt"), encoding="utf-8") as fh:
            pins = set(re.findall(r"^(\S+==\S+)\s", fh.read(), re.M))
        self.assertLessEqual(declared, pins)
        text = workflow("checks.yml")
        installs = [run_of(step) for step in steps(text) if step[0].strip() == "- name: Install toolchain"]
        self.assertEqual(installs, ["python -m pip install --quiet -r road/requirements.txt"] * 3)
        fast_install = [step for step in steps(text) if step[0].strip() == "- name: Install toolchain"][0]
        self.assertIn("        working-directory: tree", fast_install)  # the fast job's tree is in a folder of that name
        for name in ("road.yml", "checks.yml"):
            self.assertNotIn("==", "\n".join(l for l in workflow(name).split("\n")
                                               if "github.event_name ==" not in l and "outputs.run_" not in l), name)
            self.assertNotIn("pip install", workflow("road.yml"))


IDENTITIES = {  # the three modes of road/attack_identity.toml and road/approval_identity.toml: (attack's, approval's)
    "named": ('creator = "reviewer-bot"\nunbound_allowed = false\n', 'creator = "approver-bot"\nunbound_allowed = false\n'),
    "unbound": ('creator = ""\nunbound_allowed = true\n',) * 2,
    "closed": ('creator = ""\nunbound_allowed = false\n',) * 2}


def through(text, run, event_name, event):
    """The harness `run` (a RoadRun) on road.yml read as `text`."""
    read = workflow
    with patch.object(sys.modules[__name__], "workflow", lambda name: text if name == "road.yml" else read(name)):
        return run.road(event_name, event)


class RoadRun(Tmp):
    """#1114 (rule 2): road.yml's own steps, run as GitHub runs them against a fictional pull request into main, each job
    in a clone of a fictional `file://` origin whose main holds the road's programs (road_copy's, with a reviewer and an
    approver named). The file is read through `closed` (one tree: a key outside ROAD_TABLE, a held value changed, a `run:`
    holding `${{`, or an expression outside the grammar is refused before anything runs), and an event that is not a key
    of its `on:` is refused before any step. A checkout that keeps its credentials (the tier's) is a `blob:none` clone with
    the whole history, which may fetch by id later; any other is a clone at depth 1 of main alone, whose remote is then
    made unreachable. Each `run:` step is written to a file in RUNNER_TEMP and run as `bash -e <file>`, GitHub's command
    for a step that names no shell, in an environment of STEP_ENV and the step's own `env:` alone (a fresh, empty HOME).
    A `gh` of the test's own, first on PATH, serves fixtures, records every call and refuses every write. setup-python
    is a no-op: steps run under the test's python3. Not modelled: the Python version, `sparse-checkout` (the work tree
    is whole), `fetch-depth: 0` beyond "the whole history", GitHub's expression functions beyond `expression`'s."""
    N = 7

    def setUp(self):
        super().setUp()
        self.work = os.path.join(self.dir, "work")
        os.makedirs(self.work); git(self.work, "init", "-q", "-b", "main")
        self.start = commit(self.work, "the start", **{"README.md": "a\n", "packages/spine/x.py": "1\n", "evals/run_evals.py": "1\n"})
        road = road_copy(os.path.join(self.dir, "copy"), self.start)
        put(road, "attack_identity.toml", IDENTITIES["named"][0])
        put(road, "approval_identity.toml", IDENTITIES["named"][1])
        shutil.copytree(road, os.path.join(self.work, "road"))
        commit(self.work, "the road (#1)")
        self.base = commit(self.work, "main moves after the cut (#2)", **{"docs/a.md": "a\n"})
        self.served, self.bin = os.path.join(self.dir, "served"), os.path.join(self.dir, "bin")
        os.makedirs(self.served); put(self.bin, "gh", f"#!{sys.executable}\n" + FAKE_GH)
        os.chmod(os.path.join(self.bin, "gh"), 0o755)
        self.overlay = {}       # {path: text} written over each job's checkout once it is made (an identity mode, a program)
        self.after_step = None  # f(job, step index, checkout), called after each `run:` step that ran

    def pull(self, parent=None, files=None):
        """A pull request's head, cut from `parent` (main's first commit with the road): kept where GitHub keeps it,
        at refs/pull/N/head, which a clone does not fetch."""
        git(self.work, "checkout", "-q", "--detach", parent or git(self.work, "rev-parse", "main~1"))
        head = commit(self.work, "the change", **(files or {"packages/spine/x.py": "2\n", "evals/run_evals.py": "2\n"}))
        git(self.work, "checkout", "-q", "main"); git(self.work, "update-ref", f"refs/pull/{self.N}/head", head)
        return head

    def serve(self, sha, login="the-maker", statuses=(), **record):
        """GitHub's record of pull request N, its head `sha` (a key of `record` replaces its own; None leaves it out),
        and commits' statuses."""
        pull = {"number": self.N, "state": "open", "base": {"ref": "main"}, "head": {"sha": sha}, "user": {"login": login},
                **record}
        put(self.served, f"pulls-{self.N}.json", json.dumps({k: v for k, v in pull.items() if v is not None}))
        for sha, listed in dict(statuses).items():
            put(self.served, f"commits-{sha}-statuses.json", json.dumps(listed))

    def pr(self, head, login="the-maker"):
        """GitHub's pull_request_target event of pull request N at `head`: `base.sha` is the cut, where it left main."""
        found = subprocess.run(["git", "-C", self.work, "merge-base", "refs/heads/main", head], capture_output=True, text=True)
        return {"pull_request": {"number": self.N, "head": {"sha": head}, "user": {"login": login},
                                 "base": {"ref": "main", "sha": found.stdout.strip()}}}

    def plumbed(self, parent, files, message="the change", ref=None):
        """A commit built by plumbing alone (H10), on `parent`; ref: a ref it is put at (e.g. refs/heads/main), with the
        work tree detached first so that no work-tree command ever reads it."""
        made = plumb(self.work, parent, files, message)
        if ref:
            git(self.work, "checkout", "-q", "--detach"); git(self.work, "update-ref", ref, made)
        return made

    def road(self, event_name, event):
        """road.yml as written: the tier job, attack and approval where their `if:` asks (and the tier succeeded), and the
        road job (`if: always()`, held), whose NEEDS is GitHub's `toJSON(needs)` of the three. -> SimpleNamespace(jobs={id:
        (result, outputs, summary, log)}, refs={id: its checkout's ref}, calls=[gh calls], raw={id: [each step's
        $GITHUB_OUTPUT, as bytes]}, here={id: its checkout}, after={id: (`git for-each-ref`, `git ls-files -s`) in its
        checkout after the job})."""
        tree = closed(workflow("road.yml"))
        if event_name not in (tree.get("on") or {}):
            raise AssertionError(f"the harness runs no event outside road.yml's `on:`: {event_name!r} is not one of "
                                 f"{sorted(tree.get('on') or {})}")
        found = tree["jobs"]
        origin = os.path.join(tempfile.mkdtemp(dir=self.dir), "origin.git")
        git(self.dir, "clone", "-q", "--mirror", self.work, origin)
        git(origin, "config", "uploadpack.allowFilter", "true"); git(origin, "config", "uploadpack.allowAnySHA1InWant", "true")
        tip = git(origin, "rev-parse", "refs/heads/main")
        log = put(self.dir, "gh-calls.log")
        ctx = {"github": {"event_name": event_name, "event": event, "repository": "o/r", "token": "fictional-token"}, "needs": {}}
        ran, refs, raw, here_of = {}, {}, {}, {}

        def checkout(name, step):
            keeps = (step.get("with") or {}).get("persist-credentials") != "false"
            refs[name] = ""  # today's file names no ref: under pull_request_target, the base branch's tip
            here = os.path.join(tempfile.mkdtemp(dir=self.dir), "clone")
            if keeps:  # the whole history, without contents; it may fetch by id later, as the tier job does
                git(self.dir, "clone", "-q", "--no-checkout", "--filter=blob:none", "file://" + origin, here)
            else:      # main's tip alone, and nothing more can be fetched
                git(self.dir, "clone", "-q", "--no-checkout", "--depth", "1", "--single-branch", "--branch", "main",
                    "file://" + origin, here)
            git(here, "checkout", "-q", "--detach", tip)
            if not keeps:
                git(here, "remote", "set-url", "origin", "file://" + os.path.join(self.dir, "no-origin-here.git"))
            for rel, text in self.overlay.items():
                put(here, rel, text)
            return here

        def job(name):
            # a job starts in an empty folder of the run, as GitHub's in its empty workspace; its checkout replaces it
            here, said, out_log, result, ctx["steps"] = tempfile.mkdtemp(dir=self.dir), [], [], "success", {}
            temp, raw[name] = tempfile.mkdtemp(dir=self.dir), []
            for n, f in enumerate(found[name]["steps"]):
                if f.get("uses", "").startswith("actions/checkout@"):
                    here = here_of[name] = checkout(name, f)
                    continue
                if "uses" in f:  # setup-python: this machine's python3 stands for the runner's (not modelled)
                    continue
                out, summary = put(temp, "out"), put(temp, "summary")
                given = {k: text_of(v, ctx, k) for k, v in (f.get("env") or {}).items()}
                env = {"PATH": step_path(self.bin), "HOME": tempfile.mkdtemp(dir=self.dir), "RUNNER_TEMP": temp,
                       "GITHUB_OUTPUT": out, "GITHUB_STEP_SUMMARY": summary, "LANG": "C.UTF-8",
                       "FAKE_GH_DIR": self.served, "FAKE_GH_LOG": log, **given}
                assert set(env) - set(given) == set(STEP_ENV), sorted(env)
                done = subprocess.run([shutil.which("bash"), "-e", put(temp, "step.sh", f["run"])], cwd=here, env=env,
                                      capture_output=True, text=True, errors="replace")
                with open(out, "rb") as fh:
                    raw[name].append(fh.read())
                ctx["steps"][f.get("id", "")] = {"outputs": dict(l.split("=", 1) for l in raw[name][-1].decode().splitlines() if "=" in l)}
                with open(summary, encoding="utf-8", errors="replace") as fh:
                    said.append(fh.read())
                out_log.append(done.stdout + done.stderr)
                if self.after_step:
                    self.after_step(name, n, here)
                if done.returncode:
                    result = "failure"
                    break
            outputs = {k: text_of(v, ctx, k) for k, v in (found[name].get("outputs") or {}).items()}
            ran[name] = (result, outputs, "".join(said), "".join(out_log))
        job("tier")
        ctx["needs"] = {"tier": {"result": ran["tier"][0], "outputs": ran["tier"][1]}}
        for name in ("attack", "approval"):
            if ran["tier"][0] == "success" and evaluate(found[name]["if"], ctx):
                job(name)
            ctx["needs"][name] = {"result": ran[name][0] if name in ran else "skipped", "outputs": {}}
        job("road")  # `if: always()`, which `closed` holds
        with open(log, encoding="utf-8") as fh:
            calls = [json.loads(l) if l.startswith("[") else l.strip() for l in fh]
        after = {j: (git(h, "for-each-ref"), git(h, "ls-files", "-s")) for j, h in here_of.items()}
        return types.SimpleNamespace(jobs=ran, refs=refs, calls=calls, raw=raw, here=here_of, after=after)


REFUSED = "refused"
# Every scalar style the two workflow files use, and those beside them, with YAML's value written out by hand (YAML
# 1.2.2; no YAML parser is installed in this project's Pythons). A row the reader reads gives YAML's value; a row whose
# YAML value differs from what this reader would give, or which YAML refuses, or which is outside the constructs the two
# files use (H1), is refused, naming its line.
SCALARS = (  # (style, text, the value the reader gives, or REFUSED; YAML's own value, or None where YAML refuses)
    ("plain", "run: echo a#b # said\n", "echo a#b", "echo a#b"),
    ("plain", "run: git fetch origin +refs/heads/main:refs/remotes/origin/main\n", *["git fetch origin +refs/heads/main:"
                                                                                     "refs/remotes/origin/main"] * 2),
    ("plain", "if: github.event_name == 'merge_group'\n", *["github.event_name == 'merge_group'"] * 2),
    ("plain", "run: echo note: a\n", REFUSED, None),
    ("plain", "run: @a\n", REFUSED, None),
    ("flow", "needs: [tier, attack]\n", ["tier", "attack"], ["tier", "attack"]),
    ("flow", "needs: [tier, ]\n", REFUSED, ["tier"]),
    ("plain", "steps:\n  - # said\n", REFUSED, [None]),
    ("'", "run: 'it''s # not said'\n", REFUSED, "it's # not said"),
    ('"', 'python-version: "3.12"\n', "3.12", "3.12"),
    ('"', 'run: "a\\"b\\\\c"\n', REFUSED, 'a"b\\c'),
    ('"', 'run: "exit 0\\n:"\n', REFUSED, "exit 0\n:"),
    ('"', 'run: "a\\tb"\n', REFUSED, "a\tb"),
    ('"', 'run: "\\x41"\n', REFUSED, "A"),
    ("|", "run: |\n  a\n\n  b\n  # c\nk: v\n", "a\n\nb\n# c\n", "a\n\nb\n# c\n"),
    ("|", "run: |\n  a\n    b\nk: v\n", "a\n  b\n", "a\n  b\n"),
    ("|", "run: |\n  a\n  \nk: v\n", "a\n", "a\n"),
    ("|", "run: |\n    a\n  b\n", REFUSED, None),
    ("|", "run: |\n  a\n # c\n", REFUSED, "a\n"),
    ("|", "run: |\n  a\n   \nk: v\n", REFUSED, "a\n \n"),
    (">", "run: >\n  a  \n  b\n  c\n", "a   b c\n", "a   b c\n"),
    (">", "run: >\n  a\n    b\n  c\n", REFUSED, "a\n  b\nc\n"),
    (">", "run: >\n  a\n\n  b\n", REFUSED, "a\nb\n"),
    (">", "run: >\n    a\n  b\n", REFUSED, None),
    (">-", "run: >-\n  a\n  b\n", REFUSED, "a b"),
    ("|-", "run: |-\n  a\n  b\n", REFUSED, "a\nb"),
    ("|+", "run: |+\n  a\n\n", REFUSED, "a\n\n"),
    ("|2", "run: |2\n    a\n", REFUSED, "  a\n"),
    ("> #", "run: > # said\n  a\n", REFUSED, "a\n"),
)
PLAN_RUN = '        run: python3 road/decide.py plan --event pull_request_target --base HEAD --head "$HEAD_SHA"\n'
PLAN_CMD = 'python3 road/decide.py plan --event pull_request_target --base HEAD --head "$HEAD_SHA"'
VERDICT_RUN = "        run: python3 road/decide.py verdict --jobs attack,approval\n"
VERDICT_CMD = "python3 road/decide.py verdict --jobs attack,approval"
# Every way a shell can swallow a failing command, as a step's script around it (CMD), with what GitHub's `bash -e {0}`
# gives when CMD fails. `wait` without an operand returns 0 whatever its jobs gave; it is there so that the background
# command has finished (and written its outputs) before the step ends.
SWALLOWS = (("a pipe after it", 'CMD | cat >> "$RUNNER_TEMP/said.txt"', "success"),  # `cat`: in bash's own folder
            ("|| with a right side that succeeds", "CMD || true", "success"),
            ("; and a command that succeeds, at the end", "CMD; true", "failure"),
            ("a subshell ( ... ) || true", "( CMD ) || true", "success"),
            ("set +e before it", "set +e\nCMD\necho done", "success"),
            ("a background &", "CMD &\nwait", "success"),
            ("exit 0 on a later line", "CMD\nexit 0", "failure"))
NEXT_JOB = {"tier": "\n  attack:\n", "attack": "\n  approval:\n", "approval": "\n  road:\n"}


def edited(text, step_run, script):
    """road.yml with one step's `run:` replaced by `script` as a literal block (CMD in it stands for the step's command)."""
    assert text.count(step_run) == 1, step_run
    cmd = PLAN_CMD if step_run == PLAN_RUN else VERDICT_CMD
    return text.replace(step_run, "        run: |\n" + "".join(" " * 10 + l + "\n" for l in script.replace("CMD", cmd).split("\n")))


def with_step(text, job, name, script):
    """road.yml with a step `name` running `script` (a literal block) added: last in `job`, or, in the road job, just
    before its verdict step (so that it runs whatever the verdict says)."""
    step = f"      - name: {name}\n        run: |\n" + "".join(" " * 10 + l + "\n" for l in script.split("\n"))
    at = "      - name: Did every needed job pass?\n" if job == "road" else NEXT_JOB[job]
    assert text.count(at) == 1, at
    return text.replace(at, (step + at) if job == "road" else ("\n" + step.rstrip("\n") + at))


def as_github(script, cmd="false"):
    """What GitHub gives a step that names no shell: the script (CMD a command, failing by default) written to a file
    and run as `bash -e {0}`, here, outside the harness. -> "success" or "failure"."""
    d = tempfile.mkdtemp()
    try:
        path = put(d, "step.sh", script.replace("CMD", cmd) + "\n")
        done = subprocess.run(["bash", "-e", path], cwd=d, capture_output=True, env=dict(own_env(), RUNNER_TEMP=d))
        return "success" if done.returncode == 0 else "failure"
    finally:
        shutil.rmtree(d, True)


class TheReader(Tmp):
    """#1114 (rule 2): the closed reader of road.yml and checks.yml, the table of road.yml's keys and the expression
    grammar, read without running a step."""

    def test_W41_each_scalar_style_reads_as_yaml_reads_it_or_is_refused_naming_its_line(self):
        self.assertEqual(len(SCALARS), 29)
        for style, text, reader, yaml in SCALARS:
            with self.subTest(style=style, text=text):
                if reader is REFUSED:
                    with self.assertRaises(AssertionError) as caught:
                        load_workflow(text)
                    self.assertIn("the workflow reader refuses line ", str(caught.exception))
                else:
                    self.assertEqual(reader, yaml)                             # a row that reads gives YAML's value
                    self.assertEqual(load_workflow(text)[text.split(":")[0]], reader)

    def test_W41_every_construct_the_two_workflow_files_use_is_a_row_that_reads(self):
        """A style used in road.yml or checks.yml (a block header, a quote, a flow sequence) that no row above reads fails
        here, until a row says what YAML gives for it; and both files are read whole."""
        read = {style for style, _, reader, _ in SCALARS if reader is not REFUSED}
        for name in ("road.yml", "checks.yml"):
            load_workflow(workflow(name))
            for n, line in enumerate(workflow(name).split("\n"), 1):
                if line.lstrip().startswith("#"):
                    continue
                used = re.findall(r":\s+([|>]\S*)\s*(?:#.*)?$", line) + re.findall(r":\s+(['\"])", line)
                used += ["flow"] * bool(re.search(r":\s+\[", line))
                for style in used:
                    with self.subTest(file=name, line=n):
                        self.assertIn(style, read, line)

    def test_W41_the_reader_refuses_what_it_does_not_read_naming_the_line(self):
        good = "name: x\non:\n  push:\npermissions: {}\njobs:\n  a:\n    needs: [b]\n    steps:\n      - run: >\n          echo\n          one\n"
        self.assertEqual(load_workflow(good), {"name": "x", "on": {"push": None}, "permissions": {},
                                               "jobs": {"a": {"needs": ["b"], "steps": [{"run": "echo one\n"}]}}})
        for bad, said in ((good.replace("permissions: {}\n", 'permissions: {}\n"on":\n  merge_group:\n'), "a duplicated key 'on'"),
                          (good + "on:\n  pull_request:\n", "a duplicated key 'on'"),
                          (good.replace("  push:", "\tpush:"), "a tab in indentation"),
                          (good.replace("name: x", "name: &x x"), "an anchor"),
                          (good.replace("name: x", "name: *x"), "an alias"),
                          (good.replace("name: x", "name: !x x"), "a tag"),
                          (good.replace("    steps:", "    <<: {}\n    steps:"), "a merge key"),
                          (good.replace("permissions: {}", "permissions: {contents: write}"), "a flow mapping that is not empty"),
                          (good.replace("[b]", "[b, [c]]"), "nested flow"),
                          (good.replace("[b]", "[b, {}]"), "nested flow"),
                          ("---\n" + good, "a document marker"),
                          (good.replace("\n", "\r\n"), "a carriage return"),
                          (good.replace("name: x", "name: 'x'"), "a single-quoted scalar"),
                          (good.replace("[b]", "['b']"), "a quoted scalar in a flow sequence"),
                          (good.replace("name: x", 'name: "x\\\\y"'), "a backslash in a double-quoted scalar"),
                          (good.replace("run: >", "run: >-"), "a block scalar header"),
                          (good.replace("run: >", "run: |-"), "a block scalar header"),
                          (good.replace("run: >", "run: |+"), "a block scalar header"),
                          (good.replace("run: >", "run: |2"), "a block scalar header"),
                          (good.replace("          one", "            one"), "a more-indented line"),
                          (good.replace("name: x", "name: x: y"), "a `: ` in it"),
                          (good.replace("name: x", "name: ''"), "a single-quoted scalar"),
                          (good + "just words\n", "a line the reader does not read"),
                          (good.replace("  a:\n", "  a:\n     x: 1\n    y: 2\n"), "an indentation the reader does not read")):
            with self.subTest(said=said, bad=bad):
                with self.assertRaises(AssertionError) as caught:
                    load_workflow(bad)
                self.assertIn(said, str(caught.exception)); self.assertIn("line ", str(caught.exception))

    def test_W41_the_three_shell_rows_a_shell_named_by_a_step_a_job_or_the_workflow_is_refused_before_anything_runs(self):
        """The harness runs GitHub's command for a step that names no shell; a shell named anywhere is a key it does not
        read, refused by `closed` (and so by RoadRun.road) before anything runs. (W40's last three rows.)"""
        text = workflow("road.yml")
        for where, old, new in (("a step", "        id: plan\n", "        id: plan\n        shell: bash\n"),
                                ("a job", "  tier:\n", "  tier:\n    defaults:\n      run:\n        shell: bash\n"),
                                ("the workflow", "\njobs:\n", "\ndefaults:\n  run:\n    shell: bash\njobs:\n")):
            with self.subTest(where=where):
                self.assertEqual(text.count(old), 1)
                with self.assertRaises(AssertionError) as caught:
                    closed(text.replace(old, new))
                self.assertIn("a key the harness does not read", str(caught.exception))
                self.assertIn("shell" if where == "a step" else "defaults", str(caught.exception))

    def test_W42_a_run_that_holds_an_expression_is_refused_naming_the_step(self):
        text = workflow("road.yml")
        closed(text)                                                            # the control: today's file is read
        with self.assertRaises(AssertionError) as caught:
            closed(text.replace(VERDICT_RUN, "        run: echo ${{ github.token }}\n"))
        self.assertIn("a `run:` holds an expression", str(caught.exception))
        self.assertIn("jobs.road.steps[2] (Did every needed job pass?)", str(caught.exception))

    def test_W43_an_expression_outside_the_grammar_is_refused(self):
        text = workflow("road.yml")
        closed(text)                                                            # the control
        attack_if = "    if: needs.tier.outputs.run_attack == 'true'\n"
        head = "          HEAD_SHA: ${{ github.event.pull_request.head.sha }}\n"
        for old, new in ((attack_if, "    if: needs.tier.outputs.run_attack == 'true' || needs.tier.outputs.attack == 'true'\n"),
                         (attack_if, "    if: needs.tier.outputs.run_attack == 'true' && needs.tier.outputs.attack == 'true'\n"),
                         (attack_if, "    if: needs.tier.outputs.run_attack != 'false'\n"),
                         (attack_if, "    if: success()\n"),
                         (attack_if, "    if: contains(needs.tier.outputs.run_attack, 'true')\n"),
                         (head, "          HEAD_SHA: ${{ github.event.pull_request.head.sha || github.sha }}\n"),
                         (head, "          HEAD_SHA: ${{ format('{0}', github.event.pull_request.head.sha) }}\n"),
                         (head, "          HEAD_SHA: ${{ toJSON(needs) }}\n"),
                         (head, "          HEAD_SHA: ${{ github.sha }}\n"),
                         ("          NEEDS: ${{ toJSON(needs) }}\n", "          NEEDS: ${{ toJSON(github) }}\n")):
            with self.subTest(new=new):
                self.assertGreaterEqual(text.count(old), 1, old)
                with self.assertRaises(AssertionError) as caught:
                    closed(text.replace(old, new, 1))
                self.assertIn("an expression outside the harness's grammar", str(caught.exception))
        ctx = {"needs": {"tier": {"outputs": {"run_attack": "true"}}}}
        self.assertEqual([evaluate(e, ctx) for e in ("needs.tier.outputs.run_attack == 'TRUE'", "needs.tier.outputs.run_attack == 'false'",
                                                     "needs.tier.outputs.run_attack", "needs.tier.outputs.none")], [True, False, "true", ""])

    def test_W50_the_table_is_exactly_todays_keys_one_key_more_or_less_fails(self):
        text = workflow("road.yml")
        exactly_its_keys(text)                                                  # the control: today's file passes
        for level, keys in ROAD_TABLE.items():
            for k in keys:
                with self.subTest(less=(level, k)), patch.dict(ROAD_TABLE, {level: {x: w for x, w in keys.items() if x != k}}):
                    self.assertRaises(AssertionError, exactly_its_keys, text)
        for level, k in (("jobs.*", "continue-on-error"), ("jobs.*.steps.*", "shell"), ("", "defaults"), ("on", "merge_group"),
                         ("jobs.*.steps.*.with", "ref"), ("jobs.*.steps.*.env", "BASE_SHA")):
            with self.subTest(more=(level, k)), patch.dict(ROAD_TABLE, {level: {**ROAD_TABLE[level], k: H}}):
                self.assertRaises(AssertionError, exactly_its_keys, text)

    def test_W50_a_key_the_file_adds_at_any_level_is_refused_before_anything_runs(self):
        """On GitHub `continue-on-error`, a top-level `defaults:` (a shell that runs nothing) or `env:` (`SHELLOPTS:
        noexec`) changes what runs where the harness would run it as before: refused at each level."""
        text = workflow("road.yml")
        env = "          HEAD_SHA: ${{ github.event.pull_request.head.sha }}\n"
        for old, new, key in (("\njobs:\n", "\nenv:\n  SHELLOPTS: noexec\n\njobs:\n", "env"),
                              ("    branches: [ main ]\n", "    branches: [ main ]\n    paths: [ docs ]\n", "paths"),
                              ("  tier:\n    name: tier\n", "  tier:\n    name: tier\n    continue-on-error: true\n", "continue-on-error"),
                              ("  attack:\n    name: attack\n", "  attack:\n    name: attack\n    env:\n      X: y\n", "env"),
                              ("      statuses: read\n", "      statuses: read\n      actions: write\n", "actions"),
                              ("        id: plan\n", "        id: plan\n        continue-on-error: true\n", "continue-on-error"),
                              ("          persist-credentials: false\n", "          repository: o/other\n          persist-credentials: false\n",
                               "repository"),
                              (env, env + "          SHELLOPTS: noexec\n", "SHELLOPTS"),
                              ("    needs: tier\n", "    needs: [tier, road]\n", "needs"),
                              ("          sparse-checkout: road\n          persist-credentials", "          sparse-checkout: .\n          persist-credentials", "with"),
                              ("    timeout-minutes: 10\n", "    timeout-minutes: 30\n", "timeout-minutes"),
                              ("    if: always()\n", "    if: success()\n", "if"),
                              ("uses: actions/setup-python@", "uses: actions/cache@", "uses")):
            with self.subTest(key=key, new=new):
                self.assertGreaterEqual(text.count(old), 1, old)
                with self.assertRaises(AssertionError) as caught:
                    closed(text.replace(old, new, 1))
                self.assertIn(key, str(caught.exception))

    def test_W52_the_names_part_two_builds_on_exist_with_their_signatures(self):
        import inspect
        self.assertTrue(issubclass(RoadRun, Tmp)); self.assertEqual(RoadRun.N, 7)
        for name, signature in (("setUp", "(self)"), ("pull", "(self, parent=None, files=None)"),
                                ("serve", "(self, sha, login='the-maker', statuses=(), **record)"), ("road", "(self, event_name, event)")):
            self.assertEqual(str(inspect.signature(getattr(RoadRun, name))), signature, name)
        module = sys.modules[__name__]
        for name in ("workflow", "load_workflow", "closed", "commit", "git", "status", "approval", "put"):
            self.assertTrue(callable(getattr(module, name)), name)
        self.assertIs(module.tier, tier)


class TheHarness(RoadRun):
    """#1114 (rule 2): road.yml's own steps run through RoadRun as GitHub runs them: the shell, the checkouts, the
    events, the environment, the expressions."""

    def twin(self):
        """A head that adds `Road/x.py` beside main's `road/` (a twin the code-owner file cannot see): built by plumbing,
        and the founder's twin guard fails the plan step on it."""
        head = self.plumbed(git(self.work, "rev-parse", "main"), {"Road/x.py": "1\n"}, ref=f"refs/pull/{self.N}/head")
        self.assertTrue({b"Road/x.py", b"road/decide.py"} <= names_in(self.work, head))   # H10's control, first
        self.serve(head, statuses={head: []})
        return head

    def test_W40_each_way_a_shell_swallows_a_failure_gives_in_the_harness_what_bash_e_gives(self):
        """Today's plan step and verdict step, each edited the seven ways a shell can swallow its command's failure: the
        job's result in the harness is what `bash -e <file>` gives the same script run directly, never greener."""
        text = workflow("road.yml")
        twin, product = self.twin(), self.pull(parent=git(self.work, "rev-parse", "main"))
        self.serve(product, statuses={product: []})
        r = self.road("pull_request_target", self.pr(twin))                    # the controls, untouched
        self.assertEqual(r.jobs["tier"][0], "failure", r.jobs["tier"][3])
        self.assertIn("**`road` fails:** the code-owner file cannot see 1 changed path(s)", r.jobs["tier"][2])
        r = self.road("pull_request_target", self.pr(product))
        self.assertEqual([r.jobs[j][0] for j in ("tier", "attack", "road")], ["success", "failure", "failure"])
        for name, script, github in SWALLOWS:
            for step_run, head, job in ((PLAN_RUN, twin, "tier"), (VERDICT_RUN, product, "road")):
                with self.subTest(swallow=name, job=job):
                    self.assertEqual(as_github(script), github)                 # GitHub's shell, run here directly
                    self.assertEqual(as_github(script, "true"), "success")      # and the row's step passes when its command does
                    r = through(edited(text, step_run, script), self, "pull_request_target", self.pr(head))
                    result, _outputs, summary, log = r.jobs[job]
                    self.assertIn("**`road` fails:**" if job == "tier" else "### FAILS", summary, log)  # its command failed
                    self.assertEqual(result, github, log)                       # and the harness says what GitHub says

    def test_W44_an_if_compares_without_letter_case_as_github_does(self):
        head = self.pull()
        self.serve(head, statuses={head: []})
        text = workflow("road.yml")
        old = "    if: needs.tier.outputs.run_attack == 'true'\n"
        r = through(text.replace(old, old.replace("'true'", "'TRUE'")), self, "pull_request_target", self.pr(head))
        self.assertEqual((r.jobs["tier"][1]["run_attack"], "attack" in r.jobs), ("true", True))
        r = through(text.replace(old, old.replace("'true'", "'false'")), self, "pull_request_target", self.pr(head))
        self.assertEqual((r.jobs["tier"][1]["run_attack"], "attack" in r.jobs), ("true", False))   # the control

    def test_W45_W46_a_checkout_without_credentials_can_fetch_nothing_and_holds_one_commit(self):
        head = self.pull()
        self.serve(head, statuses={head: []})
        text = workflow("road.yml")
        for command, said in (("git fetch origin main", "does not appear to be a git repository"),
                              ("git rev-parse --verify HEAD~1", "Needed a single revision")):
            with self.subTest(command=command):
                r = through(with_step(text, "road", "A command", f"{command}\necho DONE-HERE"), self, "pull_request_target", self.pr(head))
                result, _o, summary, log = r.jobs["road"]
                self.assertEqual(result, "failure", log)
                self.assertIn(said, log); self.assertNotIn("DONE-HERE", log)
                self.assertNotIn("### ", summary)                                # the verdict step never ran
                r = through(with_step(text, "tier", "A command", f"{command}\necho DONE-HERE"), self, "pull_request_target", self.pr(head))
                self.assertEqual(r.jobs["tier"][0], "success", r.jobs["tier"][3])   # the control: the tier's checkout can
                self.assertIn("DONE-HERE", r.jobs["tier"][3])

    def test_W47_an_event_outside_on_is_refused_before_any_step(self):
        before = sorted(os.listdir(self.dir))
        with self.assertRaises(AssertionError) as caught:
            self.road("merge_group", {"merge_group": {"head_sha": self.base, "base_sha": self.base}})
        self.assertIn("'merge_group' is not one of ['pull_request_target']", str(caught.exception))
        self.assertEqual(sorted(os.listdir(self.dir)), before)                  # nothing was cloned, nothing ran
        head = self.pull()                                                      # the control: its four jobs run
        self.serve(head, statuses={head: [status("success", "attacked", "reviewer-bot", head),
                                          approval("success", "approved", "approver-bot", head)]})
        r = self.road("pull_request_target", self.pr(head))
        self.assertEqual([(j, r.jobs[j][0]) for j in r.jobs], [("tier", "success"), ("attack", "success"), ("approval", "success"),
                                                                ("road", "success")])
        self.assertEqual(r.refs, dict.fromkeys(("tier", "attack", "approval", "road"), ""))
        self.assertEqual(r.calls, [["api", f"repos/o/r/commits/{head}/statuses?per_page=100"]] * 2)

    def test_W48_a_step_sees_the_stated_environment_and_nothing_else(self):
        head = self.pull()
        self.serve(head, statuses={head: []})
        # bash's builtin `export -p`: every variable the step's commands are given (`env` is not on the stated PATH here)
        text = with_step(workflow("road.yml"), "road", "The environment",
                         'echo BEGIN > "$GITHUB_STEP_SUMMARY"\nexport -p >> "$GITHUB_STEP_SUMMARY"\necho END >> "$GITHUB_STEP_SUMMARY"')
        text = with_step(text, "road", "A second step", 'echo "HOME=$HOME" > "$GITHUB_STEP_SUMMARY"\nls -A "$HOME" >> "$GITHUB_STEP_SUMMARY"\n'
                         'python3 -c "import sys; print(sys.version)" >> "$GITHUB_STEP_SUMMARY"')
        r = through(text, self, "pull_request_target", self.pr(head))
        summary = r.jobs["road"][2]
        listed = summary.split("BEGIN\n", 1)[1].split("END\n", 1)[0].splitlines()
        seen = {m.group(1): m.group(2) for m in (re.fullmatch(r'declare -x ([A-Za-z_][A-Za-z0-9_]*)(?:="(.*)")?', l) for l in listed)}
        self.assertEqual(len(seen), len(listed), listed)
        self.assertEqual(set(seen), set(STEP_ENV) | set(BASH_OWN))              # the list, whole
        self.assertEqual((seen["PATH"], seen["LANG"]), (step_path(self.bin), "C.UTF-8"))
        rest = summary.split("END\n", 1)[1].split("### ", 1)[0].splitlines()   # the second step's, before the verdict's
        self.assertEqual((len(rest), rest[0][:5], rest[-1]), (2, "HOME=", sys.version), summary)  # `ls -A` of HOME: nothing
        homes = (seen["HOME"], rest[0].split("=", 1)[1])
        self.assertNotEqual(homes[0], homes[1])                                 # fresh for each step
        for home in homes:
            self.assertTrue(home.startswith(self.dir + os.sep) and home != os.environ.get("HOME"), home)

    def test_W49_the_tests_own_environment_never_reaches_a_step(self):
        head = self.pull()
        self.serve(head, statuses={head: []})
        marker = os.path.join(self.dir, "bash-env-ran")
        hook = put(self.dir, "bash_env.sh", f'echo ran > "{marker}"\n')
        config = put(self.dir, "global.gitconfig", "[road]\n\tseen = yes\n")
        script = 'echo "G=${GIT_CONFIG_GLOBAL:-none}" > "$GITHUB_STEP_SUMMARY"\necho "seen=$(git config --get road.seen || true)" >> "$GITHUB_STEP_SUMMARY"'
        with patch.dict(os.environ, {"BASH_ENV": hook, "GIT_CONFIG_GLOBAL": config}):
            r = through(with_step(workflow("road.yml"), "road", "Is it there?", script), self, "pull_request_target", self.pr(head))
            self.assertIn("G=none\nseen=\n", r.jobs["road"][2])
            self.assertFalse(os.path.exists(marker))
            summary = put(self.dir, "direct-summary")                           # the control: without the harness's list
            subprocess.run(["bash", "-e", put(self.dir, "step.sh", script)], cwd=self.work, check=True,
                           env=dict(os.environ, GITHUB_STEP_SUMMARY=summary))
            with open(summary, encoding="utf-8") as fh:
                self.assertEqual(fh.read(), f"G={config}\nseen=yes\n")
            self.assertTrue(os.path.exists(marker))

    def test_W50_a_key_outside_the_table_stops_the_harness_before_anything_runs(self):
        text, before = workflow("road.yml"), sorted(os.listdir(self.dir))
        with self.assertRaises(AssertionError) as caught:
            through(text.replace("        id: plan\n", "        id: plan\n        shell: bash\n"), self, "pull_request_target",
                    self.pr(self.base))
        self.assertIn("a key the harness does not read: ['shell']", str(caught.exception))
        self.assertEqual(sorted(os.listdir(self.dir)), before)

    def test_W52_the_fixture_and_its_event_are_the_ones_part_two_builds_on(self):
        self.assertEqual(git(self.work, "log", "--format=%s", "main"), "main moves after the cut (#2)\nthe road (#1)\nthe start")
        for name, want in (("attack_identity.toml", "reviewer-bot"), ("approval_identity.toml", "approver-bot")):
            self.assertIn(want, git(self.work, "show", f"main:road/{name}"))
        head = self.pull()
        event = self.pr(head)["pull_request"]
        self.assertEqual((event["head"]["sha"], event["base"]["sha"]), (head, git(self.work, "rev-parse", "main~1")))  # the cut
        r = self.road("pull_request_target", self.pr(head))
        self.assertEqual({k for k in vars(r)} >= {"jobs", "refs", "calls"}, True)
        self.assertTrue(all(len(v) == 4 for v in r.jobs.values()))

    # #1114, the cure round (line C's finding): everything a step can read or reach, what GitHub gives it, what the harness
    # gives it, and the probe that witnesses each place they could differ. A row with no probe is one the harness cannot
    # make match GitHub; the description's limits name it. GitHub's side is UNVERIFIED-HERE (GitHub docs, "Using jobs":
    # each job runs in a fresh runner; "Variables": GITHUB_WORKSPACE, RUNNER_TEMP, the default variables; "Workflow
    # commands": GITHUB_ENV).
    FAMILY = (  # (the thing, what GitHub gives, what the harness gives, verdict, probe)
        ("the working folder before a job's checkout", "the job's workspace, empty", "an empty folder of the run",
         "witnessed", "probe_the_folder_before_the_checkout"),
        ("a job with no checkout", "an empty workspace: `python3 road/decide.py` finds no program", "an empty folder of the run",
         "witnessed", "probe_a_job_with_no_checkout"),
        ("a git command before the checkout (the remote)", "no repository: it fails, reaching no remote",
         "no repository: it fails, reaching no remote", "witnessed", "probe_git_before_the_checkout"),
        ("the next job's folder", "a fresh runner: nothing of another job's workspace", "a folder of its own: nothing of another's",
         "witnessed (an absolute or `..` path into the run's folder reaches the others: not modelled)", "probe_the_next_jobs_folder"),
        ("a variable an earlier step exported", "not inherited (only GITHUB_ENV carries one)", "not inherited",
         "witnessed", "probe_an_earlier_steps_variable"),
        ("a variable of the test process", "none of the test's", "none (STEP_ENV and the step's own env)",
         "witnessed", "probe_the_tests_own_variable"),
        ("HOME and what is in it", "the runner's HOME, shared by the job's steps, holding the image's files",
         "a fresh, empty folder for each step: stricter, never another job's", "witnessed (the image's HOME: not modelled)",
         "probe_home"),
        ("the temporary folder", "RUNNER_TEMP emptied for each job; the runner's own /tmp", "RUNNER_TEMP fresh for each job; no TMPDIR",
         "witnessed (/tmp is the test machine's, shared by the harness's jobs: not modelled)", "probe_the_temporary_folder"),
        ("PATH", "the runner image's PATH, GitHub's own `gh`", "the harness's `gh`, then the folders of the test's python3, git, bash",
         "witnessed (a program in those folders that the image lacks: not modelled)", "probe_path"),
        ("a skipped job's result and outputs", "`skipped`, no outputs", "`skipped`, no outputs", "witnessed", "probe_a_skipped_job"),
        ("a failed job's result and outputs", "`failure`, the outputs its steps wrote; the jobs that need it skipped",
         "the same", "witnessed", "probe_a_failed_job"),
        ("GitHub's default variables (GITHUB_WORKSPACE, GITHUB_SHA, GITHUB_ENV, GITHUB_PATH, CI)", "given",
         "not given: a step reads them empty, and a write to GITHUB_ENV fails", "not modelled (stricter for a write)",
         "probe_githubs_default_variables"),
        ("the network", "the runner's internet", "whatever the test machine allows", "not modelled", None),
    )

    def served_head(self, files=None):
        head = self.pull(files=files)
        self.serve(head, statuses={head: [status("success", "attacked", "reviewer-bot", head),
                                          approval("success", "approved", "approver-bot", head)]})
        return head

    def probe(self, text, job, script, before=False, env=None):
        """road.yml with a step running `script` (a literal block) added to `job`: first in it, before its checkout, or
        last in it (in the road job, just before its verdict). A probe writes lines `PROBE key=value` to its summary."""
        step = (f"      - name: A probe of #1114's family\n" + ("        env:\n" + "".join(f"          {k}: {v}\n" for k, v in env.items())
                                                                 if env else "")
                + "        run: |\n" + "".join(" " * 10 + l + "\n" for l in script.split("\n")))
        if before:
            at = text.index("    steps:\n", text.index(f"\n  {job}:\n")) + len("    steps:\n")
            return text[:at] + step + text[at:]
        at = "      - name: Did every needed job pass?\n" if job == "road" else NEXT_JOB[job]
        assert text.count(at) == 1, at
        return text.replace(at, (step + at) if job == "road" else ("\n" + step.rstrip("\n") + at))

    def probed(self, r, job):
        return dict(l[len("PROBE "):].split("=", 1) for l in r.jobs[job][2].splitlines() if l.startswith("PROBE "))

    def probe_the_folder_before_the_checkout(self):
        text = self.probe(workflow("road.yml"), "road", 'echo "PROBE cwd=$(pwd -P)" >> "$GITHUB_STEP_SUMMARY"\n'
                          'python3 -c "import os; print(\'PROBE entries=%d\' % len(os.listdir(\'.\')))" >> "$GITHUB_STEP_SUMMARY"', before=True)
        seen = self.probed(through(text, self, "pull_request_target", self.pr(self.served_head())), "road")
        self.assertTrue(seen["cwd"].startswith(self.dir + os.sep), f"a step before its checkout ran in {seen['cwd']}, outside the run")
        self.assertEqual(seen["entries"], "0", "the folder a job starts in is not empty")

    def probe_a_job_with_no_checkout(self):
        text = workflow("road.yml")
        checkout = ("      - name: Main's programs\n        uses: actions/checkout@11d5960a326750d5838078e36cf38b85af677262  # v4.4.0\n"
                    "        with:\n          sparse-checkout: road\n          persist-credentials: false\n")
        at = text.index("    steps:\n", text.index("\n  road:\n")) + len("    steps:\n")
        self.assertEqual(text[at:at + len(checkout)], checkout)
        r = through(text[:at] + text[at + len(checkout):], self, "pull_request_target", self.pr(self.served_head()))
        self.assertEqual([r.jobs[j][0] for j in ("tier", "attack", "approval")], ["success"] * 3)   # the control
        self.assertEqual(r.jobs["road"][0], "failure", r.jobs["road"][2])
        self.assertIn("road/decide.py", r.jobs["road"][3])                     # python3 found no program to run

    def probe_git_before_the_checkout(self):
        """Never reaches a remote, whatever the harness: where a repository is found, the probe says so and stops."""
        text = self.probe(workflow("road.yml"), "tier", 'if git rev-parse --git-dir > /dev/null 2>&1; then\n'
                          '  echo "PROBE repository=here" >> "$GITHUB_STEP_SUMMARY"\n  exit 0\nfi\ngit fetch origin main', before=True)
        r = through(text, self, "pull_request_target", self.pr(self.served_head()))
        self.assertNotIn("repository", self.probed(r, "tier"), "a step before the tier's checkout found a repository")
        self.assertEqual(r.jobs["tier"][0], "failure")
        self.assertIn("not a git repository", r.jobs["tier"][3])

    def probe_the_next_jobs_folder(self):
        text = self.probe(workflow("road.yml"), "tier", 'echo left > left-by-the-tier\necho "PROBE cwd=$(pwd -P)" >> "$GITHUB_STEP_SUMMARY"')
        text = self.probe(text, "road", 'echo "PROBE cwd=$(pwd -P)" >> "$GITHUB_STEP_SUMMARY"\n'
                          'if test -e left-by-the-tier; then echo "PROBE left=seen" >> "$GITHUB_STEP_SUMMARY"; fi')
        r = through(text, self, "pull_request_target", self.pr(self.served_head()))
        tier, road = self.probed(r, "tier"), self.probed(r, "road")
        self.assertNotEqual(tier["cwd"], road["cwd"])
        self.assertNotIn("left", road, "the road job's folder holds a file the tier job left")

    def probe_an_earlier_steps_variable(self):
        text = self.probe(workflow("road.yml"), "tier", "export LEFT_BY_A_STEP=yes")
        text = self.probe(text, "tier", 'echo "PROBE left=${LEFT_BY_A_STEP:-}" >> "$GITHUB_STEP_SUMMARY"')
        r = through(text, self, "pull_request_target", self.pr(self.served_head()))
        self.assertEqual(self.probed(r, "tier"), {"left": ""})

    def probe_the_tests_own_variable(self):
        with patch.dict(os.environ, {"ROAD_SENTINEL_OF_THE_TEST": "the test's"}):
            text = self.probe(workflow("road.yml"), "road", 'echo "PROBE sentinel=${ROAD_SENTINEL_OF_THE_TEST:-}" >> "$GITHUB_STEP_SUMMARY"')
            r = through(text, self, "pull_request_target", self.pr(self.served_head()))
        self.assertEqual(self.probed(r, "road"), {"sentinel": ""})

    def probe_home(self):
        count = 'python3 -c "import os; print(\'PROBE entries=%d\' % len(os.listdir(os.environ[\'HOME\'])))" >> "$GITHUB_STEP_SUMMARY"'
        text = self.probe(workflow("road.yml"), "tier", 'echo left > "$HOME/left-by-the-tier"\necho "PROBE home=$HOME" >> "$GITHUB_STEP_SUMMARY"')
        text = self.probe(text, "road", 'echo "PROBE home=$HOME" >> "$GITHUB_STEP_SUMMARY"\n' + count)
        r = through(text, self, "pull_request_target", self.pr(self.served_head()))
        tier, road = self.probed(r, "tier"), self.probed(r, "road")
        self.assertNotEqual(tier["home"], road["home"])
        self.assertEqual(road["entries"], "0", "the road job's HOME holds what another wrote")
        for home in (tier["home"], road["home"]):
            self.assertTrue(home.startswith(self.dir + os.sep) and home != os.environ.get("HOME"), home)

    def probe_the_temporary_folder(self):
        text = self.probe(workflow("road.yml"), "tier", 'echo left > "$RUNNER_TEMP/left-by-the-tier"\necho "PROBE temp=$RUNNER_TEMP" >> "$GITHUB_STEP_SUMMARY"')
        text = self.probe(text, "road", 'echo "PROBE temp=$RUNNER_TEMP" >> "$GITHUB_STEP_SUMMARY"\necho "PROBE tmpdir=${TMPDIR:-}" >> "$GITHUB_STEP_SUMMARY"\n'
                          'if test -e "$RUNNER_TEMP/left-by-the-tier"; then echo "PROBE left=seen" >> "$GITHUB_STEP_SUMMARY"; fi')
        r = through(text, self, "pull_request_target", self.pr(self.served_head()))
        tier, road = self.probed(r, "tier"), self.probed(r, "road")
        self.assertNotEqual(tier["temp"], road["temp"])
        self.assertEqual({k: road[k] for k in road if k != "temp"}, {"tmpdir": ""}, "the road job's temporary folder holds the tier's file")

    def probe_path(self):
        elsewhere = os.path.join(self.dir, "elsewhere")
        put(elsewhere, "road-sentinel", "#!/bin/sh\necho reached\n"); os.chmod(os.path.join(elsewhere, "road-sentinel"), 0o755)
        with patch.dict(os.environ, {"PATH": elsewhere + os.pathsep + os.environ["PATH"]}):
            text = self.probe(workflow("road.yml"), "road", 'echo "PROBE gh=$(command -v gh)" >> "$GITHUB_STEP_SUMMARY"\n'
                              'if command -v road-sentinel > /dev/null; then echo "PROBE sentinel=found" >> "$GITHUB_STEP_SUMMARY"; fi')
            r = through(text, self, "pull_request_target", self.pr(self.served_head()))
        self.assertEqual(self.probed(r, "road"), {"gh": os.path.join(self.bin, "gh")})

    def probe_a_skipped_job(self):
        head = self.served_head(files={"docs/b.md": "b\n"})                         # documents only: attack and approval not asked
        text = self.probe(workflow("road.yml"), "road", 'echo "PROBE needs=$NEEDS" >> "$GITHUB_STEP_SUMMARY"', env={"NEEDS": NEEDS_JSON})
        r = through(text, self, "pull_request_target", self.pr(head))
        needs = json.loads(self.probed(r, "road")["needs"])
        self.assertEqual((needs["tier"]["result"], needs["attack"], needs["approval"]),
                         ("success", {"result": "skipped", "outputs": {}}, {"result": "skipped", "outputs": {}}))
        self.assertEqual(list(r.jobs), ["tier", "road"])

    def probe_a_failed_job(self):
        head = self.twin()                                                      # the twin guard fails the tier
        text = self.probe(workflow("road.yml"), "road", 'echo "PROBE needs=$NEEDS" >> "$GITHUB_STEP_SUMMARY"', env={"NEEDS": NEEDS_JSON})
        r = through(text, self, "pull_request_target", self.pr(head))
        needs = json.loads(self.probed(r, "road")["needs"])
        self.assertEqual(needs["tier"], {"result": "failure", "outputs": r.jobs["tier"][1]})
        self.assertEqual(needs["tier"]["outputs"]["run_attack"], "true")        # it asks for the attack ...
        self.assertEqual((needs["attack"]["result"], needs["approval"]["result"], list(r.jobs)), ("skipped", "skipped", ["tier", "road"]))

    def probe_githubs_default_variables(self):
        text = self.probe(workflow("road.yml"), "road", 'echo "PROBE given=${GITHUB_WORKSPACE:-}${GITHUB_SHA:-}${GITHUB_ENV:-}${GITHUB_PATH:-}${CI:-}" '
                          '>> "$GITHUB_STEP_SUMMARY"')
        self.assertEqual(self.probed(through(text, self, "pull_request_target", self.pr(self.served_head())), "road"), {"given": ""})

    def test_W53_everything_a_step_can_read_or_reach_is_what_github_gives_it_or_a_named_limit(self):
        """#1114's cure round: one row for each thing a step can read or reach; each row with a probe is witnessed on its
        own run of the harness, from a fresh fixture."""
        self.assertEqual(len(self.FAMILY), 13)
        for thing, _github, _harness, verdict, probe in self.FAMILY:
            if probe is None:
                self.assertTrue(verdict.startswith("not modelled"), thing)
                continue
            with self.subTest(thing=thing):
                self.setUp()                                                    # a fresh fixture for each row
                getattr(self, probe)()


class Weekly(unittest.TestCase):
    """The page counts deferred tests from merged source and still replays saved input offline."""

    def test_week_end_counts_reuse_blobs_and_never_read_founder_paths_or_symlinks(self):
        marked_oid, plain_oid = "a" * 40, "b" * 40
        hidden_oid, link_oid = "c" * 40, "d" * 40
        marked_source = textwrap.dedent('''
            import unittest
            class Sample(unittest.IsolatedAsyncioTestCase):
                @unittest.expectedFailure
                async def testDeferred(self):
                    """EXPECTED_FAILURE: The fictional writer produces a receipt.
                    EXPECTED_FAILURE_PATH: packages/spine/writer.py
                    """
                    self.fail("fictional receipt missing")
        ''')
        files = [
            {"name": "test_marked.py", "mode": 33188, "oid": marked_oid},
            {"name": "test_plain.py", "mode": 33188, "oid": plain_oid},
            {"name": "test_DOSSIER.py", "mode": 33188, "oid": hidden_oid},
            {"name": "test_link.py", "mode": 40960, "oid": link_oid},
        ]
        first = weekly.T("2026-01-05T00:00:00Z")
        second = weekly.T("2026-01-12T00:00:00Z")
        third = weekly.T("2026-01-19T00:00:00Z")
        first_sha, second_sha, third_sha = "1" * 40, "2" * 40, "3" * 40
        with (patch.object(weekly, "gh", side_effect=[[{"sha": first_sha}], [{"sha": second_sha}], [{"sha": third_sha}]]) as api,
              patch.object(weekly, "graphql", side_effect=[
                  {"repository": {"object": {"entries": files[:1]}}},
                  {"repository": {"object": {"entries": files}}},
                  {"repository": {"object": {"entries": files[1:2]}}},
                  {"repository": {
                      "b0": {"text": marked_source, "isTruncated": False},
                      "b1": {"text": "", "isTruncated": False}}},
              ]) as query):
            self.assertEqual(weekly.fetch_expected_failure_counts([first, second, third]),
                             {"2026-01-05": 1, "2026-01-12": 1, "2026-01-19": 0})
        self.assertIn("until=2026-01-04T23:59:59Z", api.call_args_list[0].args[0][0])
        blob_query = query.call_args_list[-1].args[0]
        self.assertEqual(blob_query.count(marked_oid), 1)
        self.assertEqual(blob_query.count(plain_oid), 1)
        self.assertNotIn(hidden_oid, blob_query)
        self.assertNotIn(link_oid, blob_query)

    def test_the_weekly_pages_own_self_test_passes_and_makes_no_call(self):
        done = subprocess.run([sys.executable, "-I", "-B", os.path.join(HERE, "weekly.py"), "--self-test"],
                              capture_output=True, text=True, env={"PATH": "/usr/bin:/bin"})  # no gh on this PATH
        self.assertEqual(done.returncode, 0, done.stdout[-400:] + done.stderr[-400:])
        self.assertIn("self-test: OK", done.stdout)

if __name__ == "__main__":
    unittest.main()
