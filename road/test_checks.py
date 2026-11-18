#!/usr/bin/env python3
"""road/test_checks.py: tests of road/check-fast, road/suite.py, road/scan.py, road/codeowners.py,
road/attack_status.py and road/decide.py. No network; small git repositories and small trees in a temporary
folder; under ten seconds.     python3 road/test_checks.py"""
import contextlib, importlib.machinery, importlib.util, io, json, os, subprocess, sys, tempfile, textwrap, types, unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import attack_status, codeowners, decide, scan, suite, tier  # noqa: E402

_loader = importlib.machinery.SourceFileLoader("check_fast", os.path.join(HERE, "check-fast"))
fast = importlib.util.module_from_spec(importlib.util.spec_from_loader("check_fast", _loader))
_loader.exec_module(fast)

KEY = "AK" + "IA" + "ABCDEFGHIJKLMNOP"  # a key shape, never written whole
SHA = "0123456789abcdef0123456789abcdef01234567"
OTHER = "f" * 40  # an older commit of the same pull request
ANY, NOBODY, BOT = ("", True), ("", False), ("reviewer-bot", False)  # the three states of road/attack_identity.toml


def status(state, words="d", creator="someone", commit=SHA):
    """One entry of GitHub's list of a commit's statuses."""
    return {"context": "attack", "state": state, "description": words, "creator": {"login": creator},
            "url": f"https://api.github.com/repos/o/r/statuses/{commit}"}


def put(root, rel, text=""):
    path = os.path.join(root, rel)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(text)
    return path


def git(repo, *args):
    return subprocess.run(["git", "-C", repo, "-c", "user.name=t", "-c", "user.email=t@example.edu",
                           "-c", "core.hooksPath=/dev/null", "-c", "commit.gpgsign=false", *args],
                          capture_output=True, text=True, check=True).stdout.strip()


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
        self.assertRegex(suite.image(ROOT), r"^[a-z0-9./-]+:[a-z0-9.-]+$")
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

    def test_a_walled_path_is_named_by_its_place_and_never_opened(self):
        put(self.dir, "sheets/x.md", KEY)  # were it opened, a key shape would be reported too
        for path in ("sheets/x.md", "a/sheets/x.md", "exchange/founder-lane/q.md", "x/THE_DOSSIER.md",
                     "crucible/ANSWERS_1.md", ".env", "web/.env.local", "Sheets/x.md", "x/dossier.md",
                     "a\nsheets/x"):
            found = scan.scan_change(self.dir, [("M", path)])
            self.assertEqual(found, ["walled path (changed path 1 of 1, status M)"], path)
        self.assertEqual(scan.scan_change(self.dir, [("A", "tab\there")]),
                         ["control character in a path name (changed path 1 of 1)"])
        self.assertEqual(scan.scan_change(self.dir, [("M", "worksheets/x.md"), ("M", "docs/env.md")]), [])

    def test_a_link_is_not_followed(self):
        put(self.dir, "real.txt", KEY)
        os.symlink("real.txt", os.path.join(self.dir, "link.txt"))
        self.assertEqual(scan.scan_change(self.dir, [("A", "link.txt")]), [])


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
        self.assertEqual(len(lines), len(codeowners.wall_rules(m)))
        self.assertTrue(all(line.split()[1:] == ["@librationhq/keepers"] for line in lines))
        self.assertEqual(text.count("@"), len(lines))
        self.assertTrue(all("founder" in tier.NEEDS[r["class"]] for r in codeowners.wall_rules(m)))
        self.assertEqual(sum(1 for r in m["rules"] if r["class"].startswith(("WALL-", "FLOOR-"))), len(lines))

    def test_gits_own_matcher_reads_the_file_as_the_map_reads_its_walls(self):
        """GitHub says the file follows gitignore's rules; git's matcher is asked about every tracked path of
        this tree and a list of made ones, and must own exactly the paths the map walls (in exact letter case)."""
        m = tier.load_map()
        git(self.dir, "init", "-q")
        with open(os.path.join(self.dir, ".git", "info", "exclude"), "w", encoding="utf-8") as fh:
            fh.writelines(line.split()[0] + "\n" for line in codeowners.render(m).splitlines() if not line.startswith("#"))
        paths = subprocess.run(["git", "-C", ROOT, "ls-files", "-z"], capture_output=True, check=True).stdout.split(b"\0")
        paths = [os.fsdecode(p) for p in paths if p and b"\n" not in p]
        paths += ["sheets/a/b.md", "x/sheets/a.md", "a/b/MY_DOSSIER_2/c.txt", "crucible/ANSWERS_9/deep/x", "crucible/x/ANSWERS",
                  "a/.env", "a/.env.d/b/c", ".envrc", "a/b/.gitignore", ".gitignore", "road/x/y.py", "a/road/x.py",
                  "docs/CODEOWNERS", "x/docs/CODEOWNERS", "web/vitest.config.mts", "web/a/vitest.config.ts",
                  "a/b/CLAUDE.md", "AGENTS.md", "a/REVIEW.md", ".github/workflows/road.yml", "x/.github/a",
                  "packages/spine/tests/test_policy_floors.py", "packages/spine/tests/test_policy_floors_2.py"]
        done = subprocess.run(["git", "-C", self.dir, "check-ignore", "--no-index", "--stdin", "-z"],
                              input=b"\0".join(os.fsencode(p) for p in paths), capture_output=True)
        owned = {os.fsdecode(p) for p in done.stdout.split(b"\0") if p}
        walled = {p for p in paths if "founder" in tier.NEEDS[tier.classify(p, m)[0]]}
        self.assertEqual(len(owned ^ walled), 0, f"{len(owned - walled)} owned and not walled, {len(walled - owned)} walled and not owned")
        self.assertGreater(len(walled), 40)

    def test_a_wall_path_in_another_letter_case_is_one_the_file_cannot_see(self):
        m = tier.load_map()
        self.assertEqual(codeowners.unseen([".github/workflows/road.yml", "road/tier.py", "README.md", "1_Vision.md"], m), [])
        self.assertEqual(codeowners.unseen([".GitHub/workflows/x.yml", "Road/tier.py", "a/claude.md", "README.md"], m),
                         [".GitHub/workflows/x.yml", "Road/tier.py", "a/claude.md"])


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
        self.assertEqual(attack_status.read_findings("VERDICT: PASS\n"), ("PASS", 0))
        self.assertEqual(attack_status.read_findings("VERDICT: BLOCK\nFINDING 1: x\ntext\nFINDING 2: y\n"), ("BLOCK", 2))
        self.assertEqual(attack_status.read_findings("VERDICT: CANNOT JUDGE\nwhy\n"), ("CANNOT JUDGE", 0))
        for bad in ("", "PASS\n", "VERDICT: pass\n", "VERDICT: PASSED\n", "\nVERDICT: PASS\n", "VERDICT: BLOCK\nno finding line\n"):
            self.assertRaises(ValueError, attack_status.read_findings, bad)

    def test_each_verdict_has_its_state_and_its_words(self):
        self.assertEqual(attack_status.decide("PASS", 0, False)[0], "success")
        self.assertEqual(attack_status.decide("PASS", 0, True)[0], "success")
        self.assertEqual(attack_status.decide("BLOCK", 1, False), ("failure", "1 finding"))
        self.assertEqual(attack_status.decide("BLOCK", 3, True), ("failure", "3 findings"))
        self.assertEqual(attack_status.decide("CANNOT JUDGE", 0, False), ("pending", "second reviewer owed"))
        self.assertEqual(attack_status.decide("CANNOT JUDGE", 0, True),
                         ("success", "not judged: first in the sweeper's queue"))

    def test_a_cannot_judge_is_the_second_only_when_the_newest_attack_status_that_counts_is_the_owed_one(self):
        owed = status("pending", attack_status.OWED)
        other = {**status("success", "x"), "context": "ci"}
        self.assertTrue(attack_status.is_owed([other, owed], ANY, SHA))
        self.assertFalse(attack_status.is_owed([], ANY, SHA))
        self.assertFalse(attack_status.is_owed([status("failure", "1 finding"), owed], ANY, SHA))
        self.assertFalse(attack_status.is_owed([status("pending", "other")], ANY, SHA))
        self.assertFalse(attack_status.is_owed([owed], BOT, SHA))                          # bound, and not its status
        self.assertTrue(attack_status.is_owed([status("pending", attack_status.OWED, "reviewer-bot")], BOT, SHA))
        self.assertTrue(attack_status.is_owed([status("pending", attack_status.OWED, "reviewer-bot")], ("reviewer-bot", True), SHA))
        self.assertFalse(attack_status.is_owed([owed], ("reviewer-bot", True), SHA))        # a named creator binds, whatever the other line says
        self.assertFalse(attack_status.is_owed([owed], NOBODY, SHA))                       # nobody named, unbound not allowed
        self.assertFalse(attack_status.is_owed([status("pending", attack_status.OWED, commit=OTHER)], ANY, SHA))

    def test_the_identity_file_has_three_states_and_a_missing_or_unreadable_one_counts_nothing(self):
        self.assertEqual(attack_status.identity(), NOBODY)  # the file in the tree, as it lands: closed
        write = lambda text: put(self.dir, "i.toml", text)  # noqa: E731
        self.assertEqual(attack_status.identity(write('creator = " reviewer-bot "\nunbound_allowed = false\n')), BOT)
        self.assertEqual(attack_status.identity(write('creator = ""\nunbound_allowed = true\n')), ANY)
        self.assertEqual(attack_status.identity(write('creator = ""\nunbound_allowed = false\n')), NOBODY)
        self.assertEqual(attack_status.identity(os.path.join(self.dir, "no-such-file.toml")), NOBODY)
        for bad in ("", 'creator = ""\n', "unbound_allowed = true\n", 'creator = 3\nunbound_allowed = true\n',
                    'creator = ""\nunbound_allowed = "true"\n', 'creator = ""\nunbound_allowed = 1\n',
                    'creator = ""\nunbound_allowed = true\nother = 1\n', "not toml ="):
            self.assertEqual(attack_status.identity(write(bad)), NOBODY, bad)

    def test_without_apply_it_prints_the_calls_and_makes_none(self):
        for text in ("VERDICT: PASS\n", "VERDICT: BLOCK\nFINDING: x\n", "VERDICT: CANNOT JUDGE\n"):
            code, calls, out = self.run_main(text)
            self.assertEqual((code, calls), (0, []))
            self.assertIn("NOT APPLIED", out)
            self.assertIn(f"gh api -X POST repos/o/r/statuses/{SHA}", out)
        self.assertIn("state=pending", out)
        self.assertIn("state=success", out)  # both possible writes of a cannot-judge are shown
        self.assertIn(f"gh api 'repos/o/r/commits/{SHA}/statuses?per_page=100'", out)

    def test_with_apply_it_makes_exactly_the_calls_it_prints(self):
        code, calls, _ = self.run_main("VERDICT: PASS\n", "--apply")
        self.assertEqual((code, len(calls)), (0, 1))
        self.assertEqual(calls[0][:5] + calls[0][5:7], ["gh", "api", "-X", "POST", f"repos/o/r/statuses/{SHA}", "-f", "state=success"])
        self.assertIn("context=attack", calls[0])
        code, calls, _ = self.run_main("VERDICT: BLOCK\nFINDING a\nFINDING b\n", "--apply")
        self.assertIn("state=failure", calls[0]); self.assertIn("description=2 findings", calls[0])
        code, calls, _ = self.run_main("VERDICT: CANNOT JUDGE\n", "--apply")
        self.assertEqual(len(calls), 2); self.assertIn("state=pending", calls[1])
        self.assertIn("description=second reviewer owed", calls[1])
        owed = [status("pending", attack_status.OWED)]
        code, calls, _ = self.run_main("VERDICT: CANNOT JUDGE\n", "--apply", statuses=owed)
        self.assertIn("state=success", calls[1])
        self.assertIn("description=not judged: first in the sweeper's queue", calls[1])
        code, calls, _ = self.run_main("VERDICT: CANNOT JUDGE\n", "--apply", statuses=owed, who=BOT)
        self.assertIn("state=pending", calls[1])  # bound: another creator's owed mark is not the first cannot-judge
        code, calls, out = self.run_main("VERDICT: PASS\n", who=NOBODY)
        self.assertIn("the workflow will count no status", out)
        code, calls, _ = self.run_main("VERDICT: CANNOT JUDGE\n", "--apply", fail=True)
        self.assertEqual((code, len(calls)), (1, 1))  # the read failed: nothing is set

    def test_what_it_cannot_read_it_refuses_and_calls_nothing(self):
        self.assertEqual(self.run_main("nonsense\n", "--apply")[:2], (2, []))
        out = io.StringIO()
        with contextlib.redirect_stderr(out):
            for argv in (["--repo", "o/r", "--commit", "abc", "--findings", self.findings("VERDICT: PASS\n")],
                         ["--repo", "o r;x", "--commit", SHA, "--findings", self.findings("VERDICT: PASS\n")],
                         ["--repo", "o/r", "--commit", SHA, "--findings", os.path.join(self.dir, "none")]):
                self.assertEqual(attack_status.main(argv, run=lambda call: self.fail("a call was made")), 2)


class Decide(Tmp):
    F = dict(suite=True, attack=True, founder=False, attack_after_merge=False)
    NONE = dict.fromkeys(decide.FLAGS, False)

    def test_what_a_run_needs(self):
        p = decide.plan
        after = {**self.NONE, "attack_after_merge": True}
        for mode in ("QUEUE", "NO-QUEUE", ""):  # road.yml: no code runs, the mode does not bear on it
            self.assertEqual(p("pull_request_target", mode, "", self.F), dict(fast=False, suite=False, fixed=False, attack=True))
            self.assertTrue(p("pull_request_target", mode, "", after)["attack"])
            self.assertEqual(p("pull_request_target", mode, "", self.NONE), dict.fromkeys(decide.JOBS, False))
        self.assertEqual(p("pull_request", "QUEUE", "", self.F), dict(fast=True, suite=False, fixed=False, attack=False))
        self.assertEqual(p("pull_request", "NO-QUEUE", "", self.F), dict(fast=True, suite=True, fixed=True, attack=False))
        self.assertEqual(p("pull_request", "NO-QUEUE", "", self.NONE), dict(fast=True, suite=False, fixed=False, attack=False))
        self.assertEqual(p("merge_group", "QUEUE", "", self.F), dict(fast=True, suite=True, fixed=True, attack=False))
        self.assertEqual(p("merge_group", "QUEUE", "", self.NONE), dict(fast=True, suite=False, fixed=False, attack=False))
        self.assertEqual(p("push", "QUEUE", "refs/heads/main", self.F), dict.fromkeys(decide.JOBS, False))
        self.assertEqual(p("push", "NO-QUEUE", "refs/heads/main", self.F), dict(fast=True, suite=True, fixed=True, attack=False))
        self.assertEqual(p("push", "QUEUE", "refs/heads/reform/suite-1", self.NONE), dict(fast=True, suite=True, fixed=True, attack=False))
        self.assertRaises(ValueError, p, "push", "queue", "refs/heads/main", self.F)
        self.assertRaises(ValueError, p, "pull_request", "", "", self.F)
        self.assertRaises(ValueError, p, "workflow_dispatch", "QUEUE", "", self.F)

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
        passes, words = decide.attack(True, False, [mine], BOT, SHA)                      # bound and matching
        self.assertTrue(passes); self.assertIn("Only a status created by `reviewer-bot` counts", words)
        self.assertNotIn("not bound", words)
        passes, words = decide.attack(True, False, [theirs], BOT, SHA)                    # bound and not matching
        self.assertFalse(passes); self.assertIn("no `attack` status that counts", words)
        self.assertTrue(decide.attack(True, False, [theirs, mine], BOT, SHA)[0])          # another's later status is nothing
        self.assertFalse(decide.attack(True, False, [status("failure", creator="reviewer-bot"), mine], BOT, SHA)[0])
        self.assertFalse(decide.attack(True, False, [{**mine, "creator": None}], BOT, SHA)[0])
        self.assertFalse(decide.attack(True, False, [theirs], ("reviewer-bot", True), SHA)[0])  # a name binds even if unbound is allowed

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
        # the file beside it, as it lands, is closed: no status counts on any commit, and the words say why
        for head in (SHA, OTHER):
            with contextlib.redirect_stdout(io.StringIO()) as out:
                self.assertEqual(decide.main(argv + [head]), 1)
            self.assertIn("no reviewer identity is named", out.getvalue())
        real = attack_status.identity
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

    def test_a_tier_that_cannot_be_computed_gives_the_full_weight_and_a_real_change_gets_its_flags(self):
        self.assertEqual(decide.tier_flags(self.dir, "0" * 40, SHA)[0], decide.FULL)
        git(self.dir, "init", "-q", "-b", "main")
        put(self.dir, "README.md", "a\n"); git(self.dir, "add", "."); git(self.dir, "commit", "-qm", "one")
        base = git(self.dir, "rev-parse", "HEAD")
        put(self.dir, "docs/x.md", "b\n"); git(self.dir, "add", "."); git(self.dir, "commit", "-qm", "prose")
        prose = git(self.dir, "rev-parse", "HEAD")
        put(self.dir, ".github/workflows/x.yml", "c\n"); git(self.dir, "add", "."); git(self.dir, "commit", "-qm", "wall")
        wall = git(self.dir, "rev-parse", "HEAD")
        self.assertEqual(decide.tier_flags(self.dir, base, prose)[0], self.NONE)
        for bad in ("main; rm", "--output=x", "0" * 40, ""):
            self.assertEqual(decide.tier_flags(self.dir, bad, wall)[0], decide.FULL, bad)
        flags, answer = decide.tier_flags(self.dir, "HEAD^1", "HEAD")  # names git resolves, as the workflow gives them
        self.assertEqual((flags["suite"], flags["founder"], flags["attack"]), (True, True, False))
        self.assertIn("line", answer)
        out = put(self.dir, "out.txt")
        os.environ["GITHUB_OUTPUT"] = out
        self.addCleanup(os.environ.pop, "GITHUB_OUTPUT", None)
        with contextlib.redirect_stdout(io.StringIO()) as said:
            self.assertEqual(decide.main(["plan", "--event", "pull_request", "--mode", "NO-QUEUE", "--base", base,
                                          "--head", wall, "--repo", self.dir]), 0)
        with open(out, encoding="utf-8") as fh:
            got = dict(line.rstrip("\n").split("=") for line in fh)
        self.assertEqual(got, dict(suite="true", attack="false", founder="true", attack_after_merge="false",
                                   run_fast="true", run_suite="true", run_fixed="true", run_attack="false"))
        self.assertIn("founder | YES", said.getvalue())
        with contextlib.redirect_stderr(io.StringIO()):
            self.assertEqual(decide.main(["plan", "--event", "pull_request", "--mode", "BOTH", "--base", base,
                                          "--head", wall, "--repo", self.dir]), 2)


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
        # a walled path alone is reported, not failed: the code-owner rule and each harness hold those paths
        put(self.dir, "kept.md", "plain words\n")
        verdict, words = fast.check_scan(self.dir, (base, [("M", "kept.md"), ("A", "sheets/q.md")], []))
        self.assertEqual(verdict, "ok"); self.assertIn("1 walled path(s) in this change", words)
        self.assertNotIn("sheets", words)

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


if __name__ == "__main__":
    unittest.main()
