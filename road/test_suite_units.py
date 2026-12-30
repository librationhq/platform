"""road/suite.py deals a long module as several units: every test runs in exactly one of them. Who renames, moves or
removes a test of a split module gets no red for the table's sake; a part that is not what its source says is red.

The cases: a part renamed or gone, a part matched twice, a new class, an inherited test, a module that cannot be
imported, a module left out of the settled list, a unit that fails, crashes or never starts. The truth to compare with
is unittest's own discovery, read in a process of its own, name by name."""
import collections
import contextlib
import io
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import textwrap
import time
import unittest
from unittest.mock import patch

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path[:0] = [p for p in (HERE, ROOT) if p not in sys.path]
import clocks, suite  # noqa: E402
import suite_annotations  # noqa: E402
sys.path.append(os.path.join(ROOT, "evals"))
import statespec_shards  # noqa: E402

# Lists, in a process of its own, what each name loads: by unittest's own loader, or by the one the suite's worker uses.
LISTER = """
import json, sys, unittest
sys.path.insert(0, sys.argv[1])
import suite
sys.path[0] = ""
def ids(t):
    return [i for x in t for i in ids(x)] if isinstance(t, unittest.TestSuite) else [t.id()]
names, splits = json.loads(sys.argv[2])
loader = suite.unit_loader(splits)() if splits is not None else unittest.TestLoader()
print("\\nLISTED" + json.dumps({n: ids(loader.loadTestsFromName(suite.PKG + "." + n)) for n in names}))
"""


def listed(tree, names, splits=None):
    done = subprocess.run([sys.executable, "-c", LISTER, HERE, json.dumps([names, splits])], cwd=tree,
                          capture_output=True, text=True, env={**os.environ, "PYTHONDONTWRITEBYTECODE": "1"})
    if done.returncode:
        raise AssertionError(done.stderr[-3000:])
    return json.loads(next(line for line in done.stdout.splitlines() if line.startswith("LISTED"))[6:])


LONG = """
    import os, unittest
    from packages.spine.tests.shared import Common
    from packages.spine.tests.test_plain import Plain

    def setUpModule(): print("set up long")

    class Slow(unittest.TestCase):
        @classmethod
        def setUpClass(cls): cls.ready = True
        def setUp(self):
            if os.environ.get("CRASH") == self._testMethodName: os._exit(int(os.environ.get("CODE", "3")))
            if os.environ.get("STOP") == self._testMethodName: self._outcome.result.stop()
            self.assertNotEqual(os.environ.get("FAIL"), self._testMethodName)
        def test_one(self): self.assertTrue(self.ready)
        def test_two(self): self.assertTrue(self.ready)

    class Heir(Common):
        def test_own(self): pass

    class Small(Slow):
        def test_three(self): pass
"""
PARTS = ("Heir", "Slow.test_one", "Slow.test_two")


class Tree(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.dir = os.path.realpath(folder.name)
        self.tree = os.path.join(self.dir, "tree")
        self.put(__init__="", shared="import unittest\nclass Common(unittest.TestCase):\n    def test_common(self): pass\n",
                 test_plain="import unittest\nclass Plain(unittest.TestCase):\n    def test_a(self): pass\n",
                 test_other="import unittest\nclass Other(unittest.TestCase):\n    def test_b(self): pass\n",
                 test_long=LONG)
        self.weights(test_long=100, test_plain=9, test_other=5, **{
            "test_long.Heir": 20, "test_long.Slow.test_one": 30, "test_long.Slow.test_two": 25, "test_long:remaining": 25})

    def put(self, **files):
        for name, text in files.items():
            path = Path(self.tree, suite.TESTS, name + ".py")
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(textwrap.dedent(text), encoding="utf-8")

    def weights(self, **rows):
        path = os.path.join(self.dir, "weights.tsv")
        Path(path).write_text("".join(f"{k}\t{float(v)}\n" for k, v in rows.items()), encoding="utf-8")
        patcher = patch.object(suite, "WEIGHTS", path)
        patcher.start()
        self.addCleanup(patcher.stop)

    def dealt(self, n, workers, modules=None):
        weights = suite.read_weights()
        modules = suite.discover(self.tree) if modules is None else modules
        lean = set(suite.no_database(self.tree, modules))
        return [suite.job_groups(modules, weights, k, n, workers, lean) for k in range(1, n + 1)]

    def run_job(self, job="1/1", workers=4, receipts=None, fail_early=False, **env):
        with patch.dict(os.environ, env), contextlib.redirect_stdout(io.StringIO()) as said:
            code = suite.cmd_run(self.tree, job, workers, receipts, fail_early)
        return code, said.getvalue()


class EveryTestOnce(Tree):
    def test_the_units_of_a_module_hold_its_whole_discovery_once_at_any_number_of_jobs(self):
        want = sorted(i for each in listed(self.tree, suite.discover(self.tree)).values() for i in each)
        self.assertEqual(len(want), 1 + 1 + 9)  # test_long also collects the imported Plain, as unittest does
        for n, workers in ((1, 1), (1, 2), (1, 3), (1, 4), (2, 2), (3, 2), (2, 4)):
            with self.subTest(jobs=n, workers=workers):
                groups = [g for job in self.dealt(n, workers) for g in job]
                units = [u for g in groups for u in g]
                self.assertEqual(any(u != suite.unit_module(u) for u in units), n * workers >= 4)
                held = listed(self.tree, units, suite.declared(suite.read_weights()))
                self.assertEqual(sorted(i for u in units for i in held[u]), want)
                for group in groups:  # a receipt's lane names a module once
                    self.assertEqual(len({suite.unit_module(u) for u in group}), len(group), group)

    def test_a_new_class_and_a_new_test_land_in_the_rest(self):
        self.put(test_long=LONG + "\n    class Brand(unittest.TestCase):\n        def test_new(self): pass\n"
                 + "\n    Slow.test_late = lambda self: None\n")
        rest = "test_long" + suite.REST
        held = listed(self.tree, [rest], suite.declared(suite.read_weights()))[rest]
        for name in ("Brand.test_new", "Slow.test_late", "Small.test_one", "Small.test_three"):
            self.assertEqual(held.count(f"{suite.PKG}.test_long.{name}"), 1, held)

    def test_a_module_left_out_of_the_settled_list_brings_none_of_its_units(self):
        units = [u for job in self.dealt(1, 4, ["test_other", "test_plain"]) for g in job for u in g]
        self.assertEqual(sorted(units), ["test_other", "test_plain"])

    def test_the_run_itself_runs_each_test_once_and_each_unit_has_one_time_and_one_estimate(self):
        code, said = self.run_job()
        self.assertEqual(code, 0, said)
        for name, times in (("test_one", 2), ("test_two", 2), ("test_common", 2), ("test_own", 1), ("test_three", 1), ("test_b", 1)):
            self.assertEqual(len(re.findall(rf"(?m)^\[\d\] {name} \(.*\.\.\. ok$", said)), times, name)
        timed = re.findall(rf"(?m)^{suite.MARK}\t(\S+)\t[\d.]+\t([1-9]\d*)$", said)
        units = ["test_long.Heir", "test_long.Slow.test_one", "test_long.Slow.test_two", "test_long:remaining", "test_other", "test_plain"]
        self.assertEqual(sorted(u for u, _ in timed), units)
        self.assertIn(" modules=3 tests=11 ", said)
        self.assertEqual(suite.estimates(units, suite.read_weights())["test_long:remaining"], 25.0)
        self.assertEqual(suite.estimates(["new", *units], suite.read_weights())["new"], 22.5)  # the median of the others


    def test_a_rest_with_no_test_left_finishes_and_is_green_and_keeps_a_small_weight(self):
        self.put(test_long="import unittest\nclass Heir(unittest.TestCase):\n    def test_x(self): pass\n")
        self.weights(**{"test_long": 9, "test_long.Heir": 5, "test_long:remaining": 1, "test_plain": 9, "test_other": 5})
        for receipts in (None, os.path.join(self.dir, "receipts")):
            code, said = self.run_job(workers=2, receipts=receipts)
            self.assertEqual(code, 0, said)
            self.assertRegex(said, rf"(?m)^{suite.MARK}\ttest_long:remaining\t[\d.]+\t0$")
            self.assertNotIn("did not finish", said)
        log = Path(self.dir, "job.log")
        log.write_text(said, encoding="utf-8")
        with contextlib.redirect_stdout(io.StringIO()):
            suite.cmd_weights(None, [str(log)])
        weights = suite.read_weights()
        self.assertLess(weights["test_long:remaining"], 1.0)
        self.assertEqual(suite.estimates(["test_long:remaining", "test_plain"], weights)["test_long:remaining"], weights["test_long:remaining"])


class NoModuleRunsBehindADatabaseItDoesNotUse(Tree):
    """A module without a database could pass behind one with a database only because that one prepared the interpreter.
    Here `test_needs` sets a name in the interpreter as its database starts, and `test_plain` passes only with that name."""
    def setUp(self):
        super().setUp()
        self.put(db_util="import sys\n\ndef start_db(): sys.fictional_database = True\n",
                 test_needs="import unittest\nfrom packages.spine.tests.db_util import start_db\n"
                            "class Needs(unittest.TestCase):\n    def test_n(self): start_db()\n",
                 test_plain="import sys, unittest\nclass Plain(unittest.TestCase):\n"
                            "    def test_a(self): self.assertTrue(hasattr(sys, 'fictional_database'))\n")
        self.weights(test_needs=100, test_plain=9, test_other=5, test_long=1)

    def test_a_module_that_leans_on_a_database_it_does_not_name_is_red_in_every_shape(self):
        for workers, fail_early in ((1, False), (1, True), (2, False), (2, True), (4, False)):
            with self.subTest(workers=workers, fail_early=fail_early):
                code, said = self.run_job(workers=workers, fail_early=fail_early)
                self.assertEqual(code, 1, said)
                self.assertRegex(said, r"(?m)^\[\d\] FAIL: test_a \(packages\.spine\.tests\.test_plain\.Plain")
        plans = lambda **how: re.findall(r"(?m)^suite: job 1 of 1, process \d of \d: \d+ \w+: (.*)$", self.run_job(**how)[1])  # noqa: E731
        self.assertEqual(plans(workers=1), ["test_plain test_other test_long test_needs"])
        self.assertEqual(plans(workers=2), ["test_needs", "test_plain test_other test_long"])

    def test_no_process_of_the_real_suite_holds_both_kinds(self):
        modules, weights = suite.discover(ROOT), suite.read_weights()
        lean = set(suite.no_database(ROOT, modules))
        self.assertTrue(lean); self.assertTrue(set(modules) - lean)
        for n, workers in ((24, 2), (16, 4), (12, 4), (8, 4), (16, 2), (1, 2)):
            with self.subTest(jobs=n, workers=workers):
                groups = [g for k in range(1, n + 1) for g in suite.job_groups(modules, weights, k, n, workers, lean)]
                self.assertEqual(len(groups), n * workers)
                for group in groups:
                    self.assertEqual(len({suite.unit_module(u) in lean for u in group}), 1, group)


class ASplitThatNoLongerFitsIsRed(Tree):
    def red(self, *want):
        code, said = self.run_job()
        self.assertEqual(code, 1, said)
        for words in want:
            self.assertIn(words, said)
        return said

    def test_a_part_that_holds_no_test_turns_its_own_unit_and_the_rest_red_and_no_other(self):
        self.put(test_long=LONG + "\n    del Heir.test_own, Common.test_common\n")  # the source shows a test, the import takes it away
        said = self.red("test_long.Heir holds no test")
        self.assertEqual(said.count("test_long.Heir holds no test"), 2, said)
        self.assertRegex(said, r"exits=(?=.*1)(?=.*0)[01](,[01]){3} FAIL")

    def test_a_part_matched_twice_is_red(self):
        self.put(test_long=LONG + "\n    Again = Heir\n")
        self.red("test_long.Heir holds a test twice")

    def test_a_test_two_parts_claim_is_red(self):
        self.weights(**{"test_long": 9, "test_long.Slow": 5, "test_long.Slow.test_one": 3, "test_long:remaining": 1})
        self.assertIn("in two parts", self.red())

    def test_a_split_module_that_cannot_be_imported_is_red_in_every_unit(self):
        self.put(test_long="import fictional_missing_module\n" + textwrap.dedent(LONG))
        self.assertEqual(self.red().count("ERROR: test_long ("), 4)  # each of its four units has its own process here
        self.put(test_long="raise RuntimeError('fictional')\n" + textwrap.dedent(LONG))  # any other error ends the process, as for a whole module
        self.assertRegex(self.red(), r"exits=1,1,1,1 FAIL")

    def test_a_split_module_whose_load_tests_makes_its_own_suite_is_red(self):
        self.put(test_long=LONG + "\n    class Own(unittest.TestSuite): pass\n    def load_tests(loader, tests, pattern): return Own(tests)\n")
        self.red("its load_tests makes a suite of its own")

    def test_a_test_named_at_import_by_its_place_in_an_unordered_set_is_no_part(self):
        made = LONG + """
    class Made(unittest.TestCase): pass
    words = ["alpha", "beta", "gamma", "delta", "epsilon", "zeta"]
    turn = int(os.environ["SPINE_TEST_WORKER"])  # a set of strings has another order in each process
    for i, word in enumerate(words[turn:] + words[:turn]):
        def t(self, word=word): self.assertNotEqual(word, os.environ["RED"])
        setattr(Made, f"test_case_{i}", t)
"""
        self.put(test_long=made)
        self.weights(**{"test_long": 9, "test_long.Made.test_case_0": 5, "test_long:remaining": 4, "test_plain": 1, "test_other": 1})
        for red in ("alpha", "beta", "gamma", "delta", "epsilon", "zeta"):
            with self.subTest(red=red):
                code, said = self.run_job(workers=2, RED=red)
                self.assertEqual(code, 1, f"{red} is red and never ran: {said[-120:]}")

    def test_the_processes_of_one_run_order_a_set_alike_and_the_job_says_how(self):
        words = {"alpha", "beta", "gamma", "delta", "epsilon", "zeta"}
        self.put(test_long="import unittest\nWORDS = list(" + repr(sorted(words)).replace("[", "{").replace("]", "}") + ")\n" + "".join(
            f"class C{k}(unittest.TestCase):\n    def test_it(self): print('WALKED', WORDS[{k}], 'ORDER', hash('fictional'))\n" for k in range(6)))
        self.weights(**{"test_long": 9, "test_plain": 1, "test_other": 1, "test_long:remaining": 1, **{f"test_long.C{k}": 1 for k in range(5)}})

        def job(**env):
            kept = {k: v for k, v in os.environ.items() if k not in ("PYTHONHASHSEED", "GITHUB_RUN_ID", "GITHUB_RUN_ATTEMPT")}
            with patch.dict(os.environ, kept, clear=True):
                code, said = self.run_job(workers=8, **env)
            self.assertEqual(code, 0, said)
            rows = re.findall(r"WALKED (\w+) ORDER (\S+)", said)
            self.assertEqual(len(rows), 6)
            return said.splitlines()[0], [word for word, _ in rows], {order for _, order in rows}

        def order(seed):
            return subprocess.run([sys.executable, "-c", "print(hash('fictional'))"], env={**os.environ, "PYTHONHASHSEED": seed},
                                  capture_output=True, text=True, check=True).stdout.strip()
        for env, seed in (({"GITHUB_RUN_ID": "51938608971"}, "399001419"), ({"GITHUB_RUN_ID": "51938608971", "GITHUB_RUN_ATTEMPT": "2"}, "399001419"),
                          ({"GITHUB_RUN_ID": "51938608972"}, "399001420"), ({"GITHUB_RUN_ID": "51938608971", "PYTHONHASHSEED": "7"}, "7")):
            with self.subTest(env):
                first, walked, orders = job(**env)
                self.assertEqual((sorted(walked), orders), (sorted(words), {order(seed)}))
                self.assertEqual(first, f"suite: order of sets in job 1 of 1: PYTHONHASHSEED={seed}")
        for env in ({}, {"GITHUB_RUN_ID": "no number"}):  # nobody asked for an order: each process keeps its own
            first, _walked, orders = job(**env)
            self.assertEqual(len(orders), 6)
            self.assertIn("process 1 of ", first)

    def test_a_process_that_a_test_starts_orders_a_set_anew_as_a_restarted_server_does(self):
        """Else what the product keeps by `hash()`, or by the order of a set, is found again in the test and lost by a real restart."""
        kept = Path(self.dir, "kept.txt")
        self.put(test_long="import subprocess, sys, unittest\nKEY = \"print(hash('fictional'))\"\n" + "".join(
            f"class C{k}(unittest.TestCase):\n    def test_it(self):\n"
            "        again = subprocess.run([sys.executable, '-c', KEY], capture_output=True, text=True, check=True).stdout.strip()\n"
            f"        with open({str(kept)!r}, 'a') as fh: fh.write(f\"{{hash('fictional')}} {{again}}\\n\")\n" for k in range(3)))
        self.weights(**{"test_long": 9, "test_plain": 1, "test_other": 1, "test_long:remaining": 1, "test_long.C0": 1, "test_long.C1": 1})
        for workers in (1, 4):  # the module whole, and in its units
            for receipts in (None, os.path.join(self.dir, f"receipts-{workers}")):  # each way in which a worker starts
                with self.subTest(workers=workers, receipts=bool(receipts)), patch.dict(os.environ, {"GITHUB_RUN_ID": "51938608971"}):
                    os.environ.pop("PYTHONHASHSEED", None)
                    kept.write_text("", encoding="utf-8")
                    code, said = self.run_job(workers=workers, receipts=receipts)
                    self.assertEqual(code, 0, said)
                    first, again = zip(*(line.split() for line in kept.read_text(encoding="utf-8").splitlines()))
                    self.assertEqual((len(first), len(set(first))), (3, 1), first)  # the run's one order
                    self.assertEqual(set(first) & set(again), set(), "a process that a test starts is the twin of the first one")

    def test_a_part_is_a_statement_of_the_modules_own_source_and_nothing_made_or_replaced_at_import(self):
        case = "class {}(unittest.TestCase):\n    def test_a(self): pass\n    def test_b(self): pass\n"
        made = "import unittest\n" + case.format("Rest")
        twice = "def twice(test):\n    def run(self): test(self); test(self)\n    return run\n"  # no functools.wraps
        loop = "for i in range(2):\n    X = type('Made' + str(i), (unittest.TestCase,), {'test_a': lambda self: None}); globals()[X.__name__] = X\n"
        for label, part, text, by_source in (
                ("a class", "X", case.format("X"), None),
                ("a method", "X.test_a", case.format("X"), None),
                ("ones that unittest decorates", "X.test_a", "from unittest.mock import patch\n" "@patch.dict('os.environ', {})\n" + case.format("X").replace(
                    "    def test_a(self)", "    @unittest.skipIf(False, 'no')\n    @patch('os.sep', '/')\n    def test_a(self, _sep=None)"), None),
                ("a method with a decorator of its own", "X.test_a", twice + case.format("X").replace("    def test_a", "    @twice\n    def test_a"), True),
                ("a class with a decorator of its own", "X", "def again(c): return type('X', (c,), {})\n@again\n" + case.format("X"), True),
                ("a method wrapped later", "X.test_a", twice + case.format("X") + "X.test_a = twice(X.test_a)\n", True),
                ("a method wrapped in its class", "X.test_a", twice + case.format("X") + "    test_a = twice(test_a)\n", True),
                ("a coroutine", "X.test_a", "class X(unittest.IsolatedAsyncioTestCase):\n    async def test_a(self): pass\n", None),
                ("a class with inherited tests only", "X", "class X(Rest): pass\n", True),
                ("a class that only its heirs run", "X", case.format("X").replace("(unittest.TestCase)", "") + "class Y(X, unittest.TestCase): pass\n", True),
                ("a method of such a class", "X.test_a", "class Z: pass\n" + case.format("X").replace("unittest.TestCase", "Z")
                 + "class Y(X, unittest.TestCase): pass\n", True),
                ("a class taken away after its heirs", "X", case.format("X") + "class Y(X): pass\ndel X\n", True),
                ("a class made in a loop", "Made0", loop, True),
                ("a class under an if", "X", "if True:\n" + "".join("    " + row + "\n" for row in case.format("X").splitlines()), True),
                ("a method under an if", "X.test_a", "class X(unittest.TestCase):\n    if True:\n        def test_a(self): pass\n", True),
                ("an inherited method", "X.test_a", "class X(Rest): pass\n", True),
                ("a method by another name", "X.test_c", case.format("X") + "    test_c = test_a\n", True),
                ("a class written twice", "X", case.format("X") * 2, True),
                ("a method written twice", "X.test_a", case.format("X") + "    def test_a(self): pass\n", True),
                ("a method of a class written twice", "X.test_a", "class X(unittest.TestCase): pass\n" + case.format("X"), True),
                ("a method replaced at import", "X.test_a", case.format("X") + "def t(self): pass\nsetattr(X, 'test_a', t)\n", False),
                ("a class replaced at import", "X", case.format("X") + "globals()['X'] = type('X', (Rest,), {})\n", False),
                ("a class replaced where the source shows it", "X", case.format("X") + "X = type('X', (Rest,), {})\n", True)):
            with self.subTest(label):
                self.put(test_long=made + text)
                self.weights(**{"test_long": 9, f"test_long.{part}": 5, "test_long:remaining": 4, "test_plain": 1, "test_other": 1})
                code, said = self.run_job(workers=2)
                refused = f"ValueError: test_long.{part} {suite.NOT_OWN}"
                self.assertEqual((code, said.count(refused)), (1, 2) if by_source is False else (0, 0), said)  # its unit and the rest
                if by_source:  # no part from the start: each test of the module runs once, in the rest
                    names = [i for each in listed(self.tree, ["test_long"]).values() for i in each]
                    self.assertEqual(sorted(re.findall(r"(?m)^\[\d\] \w+ \((\S+test_long\.\S+)\)", said)), sorted(names))
                    self.assertRegex(said, rf"(?m)^suite: no part in this tree: test_long\.{re.escape(part)} ")
                faults = suite.split_faults(self.tree, suite.read_weights())  # the same without an import, but for what is replaced
                self.assertEqual([f.partition(":")[0] for f in faults], [f"test_long.{part} {suite.NOT_OWN}"] if by_source else [])

    def test_a_split_is_held_against_the_sources_without_an_import(self):
        def faults():
            return suite.split_faults(self.tree, suite.read_weights())
        self.put(test_long="raise SystemExit('imported')\n" + textwrap.dedent(LONG))
        self.assertEqual(faults(), [])
        self.put(test_long=LONG.replace("Heir", "Heiress").replace("test_two", "test_too"))
        self.assertEqual([f.split()[0] for f in faults()], ["test_long.Heir", "test_long.Slow.test_two"])
        self.put(test_long=LONG)
        self.weights(**{"test_long": 9, "test_long.Slow": 5, "test_long.Slow.test_one": 3, "test_gone": 1, "test_gone.Old": 1})
        self.assertRegex("\n".join(faults()), r"\Atest_gone is split and .* no such module.*\ntest_long.Slow.test_one is in two parts.*\Z")

    def test_a_declaration_that_names_no_part_is_refused(self):
        for row in ("test_long.Slow.test_one.more", "test_long:rest", "test_long.", "test_long.Slow.helper"):
            self.weights(**{"test_long": 9, row: 5})
            with self.assertRaises(SystemExit, msg=row):
                suite.job_groups(["test_long"], suite.read_weights(), 1, 1, 4, {"test_long"})


class WhoRenamesATestGetsNoRedForTheTable(Tree):
    """The table names parts of long modules. A change that renames, moves or removes a test, a class or a whole module does
    not touch the table: every test that is there runs once, the job is green, and a line says what the table still names."""
    def names(self, said):
        return sorted(re.findall(r"(?m)^\[\d\] \w+ \((\S+)\)", said))

    def test_every_test_of_the_changed_module_runs_once_and_a_red_one_is_red(self):
        two = "        def test_two(self): self.assertTrue(self.ready)\n"
        for label, text, gone, units in (
                ("a class renamed", LONG.replace("Heir", "Heiress"), ["test_long.Heir"], 3),
                ("a test renamed", LONG.replace("test_two", "test_too"), ["test_long.Slow.test_two"], 3),
                ("a test moved to a new class", LONG.replace(two, "") + "\n    class Brand(Slow):\n" + two, ["test_long.Slow.test_two"], 3),
                ("a class emptied", LONG.replace("class Heir(Common):\n        def test_own", "class Heir(unittest.TestCase):\n        def helper"),
                 ["test_long.Heir"], 3),
                ("a class made the base of two", LONG.replace("def test_own(self): pass", "def own(self): pass") + "".join(
                    f"\n    class {name}(Heir):\n        def test_{name}(self): self.own()\n" for name in ("First", "Second")), ["test_long.Heir"], 3),
                ("a test decorated", LONG.replace("    class Slow(", "    def twice(test):\n        def run(self): test(self)\n        return run\n\n"
                                                  "    class Slow(").replace("        def test_two", "        @twice\n        def test_two"),
                 ["test_long.Slow.test_two"], 3),
                ("all of them renamed", LONG.replace("Heir", "Heiress").replace("class Slow(", "class Slower(").replace("(Slow)", "(Slower)"),
                 ["test_long.Heir", "test_long.Slow.test_one", "test_long.Slow.test_two"], 1),
                ("the module renamed", None, ["test_long"], 0)):
            with self.subTest(label):
                self.put(test_long=text or "")
                if text is None:
                    os.rename(Path(self.tree, suite.TESTS, "test_long.py"), Path(self.tree, suite.TESTS, "test_longer.py"))
                    self.put(test_longer=LONG)
                want = sorted(i for each in listed(self.tree, suite.discover(self.tree)).values() for i in each)
                for workers in (1, 2, 4):
                    code, said = self.run_job(workers=workers)
                    self.assertEqual((code, self.names(said)), (0, want), said)
                    self.assertEqual(re.findall(r"(?m)^suite: no part in this tree: (\S+)", said), gone)
                plan = [u for g in re.findall(r"(?m)^suite: job 1 of 1, process \d of \d: \d+ \w+: (.*)$", said) for u in g.split()]
                self.assertEqual(sum(suite.unit_module(u) == "test_long" for u in plan), units, plan)
                self.assertEqual(self.run_job(FAIL="test_three")[0], 1)  # the rest, or the whole module, is still judged

    def test_the_seconds_of_a_part_that_is_gone_count_for_the_rest(self):
        self.put(test_long=LONG.replace("Heir", "Heiress").replace("test_two", "test_too"))
        before = suite.read_weights()
        fit, gone = suite.fitting(self.tree, before)
        self.assertEqual(len(gone), 2)
        self.assertEqual(fit, {"test_long": 100.0, "test_long.Slow.test_one": 30.0, "test_long:remaining": 70.0, "test_plain": 9.0, "test_other": 5.0})
        self.assertEqual(before, suite.read_weights())
        self.put(test_long=LONG)
        self.assertEqual(suite.fitting(self.tree, before), (before, []))


class WhatIsReported(Tree):
    """Receipts, annotations and the verdict say the truth for a unit that fails, crashes or never starts."""
    def setUp(self):
        super().setUp()
        git = ["git", "-C", self.tree, "-c", "user.name=Example", "-c", "user.email=example@example.edu"]
        for words in (["init", "--quiet"], ["add", "."], ["commit", "--quiet", "-m", "Fictional tree"]):
            subprocess.run([*git, *words], check=True)
        self.commit = subprocess.check_output([*git, "rev-parse", "HEAD"], text=True).strip()

    def lanes(self, name, **env):
        folder = os.path.join(self.dir, name)
        code, said = self.run_job(receipts=folder, **env)
        receipt, _ = suite_annotations.collect(Path(self.tree), Path(folder), self.commit, None)
        plan = [re.search(rf"process {w} of 4: \d+ \w+: (.*)", said)[1].split() for w in range(1, 5)]
        return code, said, {tuple(units): lane for units, lane in zip(plan, receipt["lanes"])}

    def lane(self, lanes, unit):
        return next(lane for units, lane in lanes.items() if unit in units)

    def test_a_green_run(self):
        code, _said, lanes = self.lanes("green")
        self.assertEqual((code, sum(lane["result"]["tests"] for lane in lanes.values())), (0, 11))
        self.assertEqual({lane["state"] for lane in lanes.values()}, {"completed"})

    def test_a_unit_that_fails_is_named_with_its_test_and_line(self):
        code, said, lanes = self.lanes("fails", FAIL="test_two")
        self.assertEqual(code, 1)
        failures = self.lane(lanes, "test_long.Slow.test_two")["failures"]
        self.assertEqual([(f["test"], f["assertion"]["path"]) for f in failures],
                         [(f"{suite.PKG}.test_long.Slow.test_two", f"{suite.TESTS}/test_long.py")])
        self.assertEqual(self.lane(lanes, "test_long.Slow.test_one")["failures"], [])
        shown = [line for line in suite_annotations.publish(dict(commit=self.commit, version=1, lanes=list(lanes.values())))
                 if line.startswith("::error")]
        self.assertTrue(any("test_long.Slow.test_two" in line for line in shown), shown)

    def test_a_unit_that_crashes_even_with_exit_code_zero_is_red_and_the_others_are_not(self):
        for exit_code in ("3", "0"):
            with self.subTest(exit_code):
                code, said, lanes = self.lanes("crash" + exit_code, CRASH="test_two", CODE=exit_code)
                self.assertEqual(code, 1, said)
                lane = self.lane(lanes, "test_long.Slow.test_two")
                self.assertEqual((lane["state"], lane["activity"]),
                                 ("no_result", {"module": f"{suite.PKG}.test_long", "phase": "test", "open": True}))
                self.assertEqual(self.lane(lanes, "test_long.Slow.test_one")["state"], "completed")

    def test_a_unit_that_never_starts_is_red(self):
        self.put(test_long="import os\nos._exit(0)\n" + textwrap.dedent(LONG))
        code, said, lanes = self.lanes("never")
        self.assertEqual(code, 1, said)
        self.assertEqual({self.lane(lanes, u)["state"] for u in lanes for u in u if u.startswith("test_long")}, {"no_result"})

    def test_a_split_that_no_longer_fits_is_a_failure_of_its_module(self):
        self.put(test_long=LONG + "\n    Again = Heir\n")
        code, _said, lanes = self.lanes("drift")
        self.assertEqual(code, 1)
        for unit in ("test_long.Heir", "test_long:remaining"):
            self.assertEqual([(f["kind"], f["module"]) for f in self.lane(lanes, unit)["failures"]], [("error", f"{suite.PKG}.test_long")])


class ALostUnit(Tree):
    """A job is green only when every unit it was dealt ran to its end, whatever the other units of the module did."""
    def setUp(self):
        super().setUp()
        self.setUpUnits()

    def setUpUnits(self):  # two processes: [test_plain, test_long.Heir] and [test_long:remaining, test_other]
        self.put(test_long=LONG)
        self.weights(**{"test_plain": 9, "test_long": 5, "test_long:remaining": 3, "test_long.Heir": 1, "test_other": 1})

    def ended(self, **options):
        """-> (exit code, the units with a time, the units named as not finished, what the job said)"""
        code, said = self.run_job(workers=2, **options)
        timed = re.findall(rf"(?m)^{suite.MARK}\t(\S+)\t", said)
        left = [u for line in re.findall(r"(?m)^suite: job 1 of 1 did not finish: (.*)$", said) for u in line.split()]
        self.assertEqual(sorted(timed + left), ["test_long.Heir", "test_long:remaining", "test_other", "test_plain"], said)
        return code, sorted(timed), sorted(left), said

    def test_a_unit_that_never_ran_or_never_ended_turns_the_job_red_though_its_sister_ran(self):
        # test_long imports Plain, so its rest runs that class too: only Ends may do the harm
        plain = ("import os, unittest\nclass Plain(unittest.TestCase):\n    def test_a(self): pass\n"
                 "class Ends(unittest.TestCase):\n    def test_z(self): {}\n")
        claims = "print('\\nRan 1 test in 0.000s\\n\\nOK', flush=True); os._exit(0)"
        for fail_early in (False, True):
            with self.subTest("all ran", fail_early=fail_early):
                self.put(test_plain=plain.format("pass"))
                self.assertEqual(self.ended(fail_early=fail_early)[::2], (0, []))
            for label, does in (("stops the run", "self._outcome.result.stop()"), ("ends the process and says OK", claims)):
                with self.subTest(label, fail_early=fail_early):  # test_plain runs before Heir, or after it with fail_early
                    self.put(test_plain=plain.format(does))
                    code, timed, left, said = self.ended(fail_early=fail_early)
                    self.assertEqual((code, "test_plain" in left, "test_long.Heir" in left), (1, True, not fail_early), said)
                    if not fail_early:
                        self.assertEqual(left, ["test_long.Heir", "test_plain"])
                        self.assertIn("test_long:remaining", timed)  # its sister ran, in the other process
            for label, does in (("stops the run", "self._outcome.result.stop()"), ("ends the process and says OK", claims)):
                with self.subTest("one unit alone: " + label, fail_early=fail_early):  # every module still has a time
                    self.put(test_plain=plain.format("pass"), test_long=LONG.replace("def test_own(self): pass", f"def test_own(self): {does}"))
                    self.weights(**{"test_long": 90, "test_long.Heir": 80, "test_long:remaining": 3, "test_plain": 1, "test_other": 1})
                    code, timed, left, said = self.ended(fail_early=fail_early)
                    self.assertEqual((code, "test_long.Heir" in left), (1, True), said)
                    if not fail_early:  # with it, the other process may be stopped before its end
                        self.assertEqual((left, "test_long:remaining" in timed), (["test_long.Heir"], True), said)
            self.setUpUnits()
            with self.subTest("a unit ends its own process", fail_early=fail_early):
                self.put(test_plain=plain.format("pass"))
                code, _timed, left, said = self.ended(fail_early=fail_early, CRASH="test_three", CODE="0")
                self.assertEqual((code, "test_long:remaining" in left), (1, True), said)

    def test_a_line_that_only_informs_begins_with_nothing_that_a_reader_of_a_jobs_output_claims(self):
        # road/runner/host-job/evidence.py judges every line that begins so, and one it does not know refuses the whole job
        claims = "suite: job ", "ROAD-SECONDS", "ROAD-SUITE", "[1] ", "[2] "
        known = (r"suite: job 1 of 1(?:, process [12] of 2: 2 (?:units|modules): \S+ \S+| did not finish: .+)"
                 r"|ROAD-SECONDS\t\S+\t\d+\.\d\t\d+|ROAD-SUITE job=1/1 processes=2 .+ (?:ok|FAIL)|\[[12]\] .*")
        with patch.dict(os.environ, GITHUB_RUN_ID="42"):
            for label, does in (("green", "pass"), ("red", "self.fail('fictional red')"), ("lost", "os._exit(0)")):
                for fail_early in (False, True):
                    with self.subTest(label, fail_early=fail_early):
                        self.put(test_plain="import os, unittest\nclass Plain(unittest.TestCase):\n    def test_a(self): " + does)
                        said = self.ended(fail_early=fail_early)[-1]
                        lines = said.splitlines()
                        self.assertEqual([x for x in lines if x.startswith(claims) and not re.fullmatch(known, x)], [])
                        informs = [x for x in lines if "PYTHONHASHSEED=" in x or "red in job" in x]  # and what they inform of
                        self.assertEqual([x for x in informs if x.startswith(claims)], [])
                        self.assertEqual((len(informs) > 0, len(informs) > 1), (True, label == "red"), said)

    def test_a_red_unit_is_red_also_when_its_process_ends_with_zero(self):
        ends = "import atexit; atexit.register(os._exit, 0); self.fail('fictional red')"
        self.put(test_long=LONG.replace("def test_own(self): pass", f"def test_own(self): {ends}"))
        code, _timed, _left, said = self.ended()
        self.assertIn("suite: red in job 1 of 1: test_long.Heir\n", said)
        self.assertEqual(code, 1, said[-300:])

    def test_a_red_unit_is_named_while_its_process_still_runs_the_next_unit(self):
        # the test of the next unit goes on when the line is out: a job that says it at its end keeps it waiting
        self.put(test_plain="import unittest\nclass Plain(unittest.TestCase):\n    def test_a(self): self.fail('fictional red')\n",
                 test_long="""
            import os, time, unittest
            class Heir(unittest.TestCase):
                def test_own(self):
                    end = time.monotonic() + 20
                    while not os.path.exists(os.environ["SEEN"]):
                        self.assertLess(time.monotonic(), end, "the red line did not come")
                        time.sleep(0.02)
        """)
        seen, line = os.path.join(self.dir, "seen"), "suite: red in job 1 of 1: test_plain\n"
        class Output(io.StringIO):
            def write(self, text):
                if text == line:
                    Path(seen).touch()
                return super().write(text)
        for receipts in (None, os.path.join(self.dir, "receipts")):
            with self.subTest(receipts=bool(receipts)), contextlib.redirect_stdout(Output()) as said:
                with patch.dict(os.environ, SEEN=seen):
                    self.assertEqual(suite.cmd_run(self.tree, "1/1", 2, receipts), 1)
                self.assertEqual([row for row in said.getvalue().splitlines(True) if "red in job" in row], [line], said.getvalue())
                log = Path(self.dir, "job.log")
                log.write_text(said.getvalue(), encoding="utf-8")
                measured = suite.read_logs([str(log)])[0]  # the reader of the logs counts no unit twice for it
                self.assertEqual({u: len(s) for u, s in measured.items()},
                                 dict.fromkeys(("test_plain", "test_long.Heir", "test_long:remaining", "test_other"), 1))
                os.remove(seen)

    def test_fail_early_names_the_red_unit_and_the_units_that_did_not_run(self):
        self.put(test_long=LONG.replace("def test_own(self): pass", "def test_own(self): self.fail('fictional red')"))
        code, timed, left, said = self.ended(fail_early=True)
        self.assertEqual((code, "test_long.Heir" in timed, "test_plain" in left), (1, True, True), said)
        self.assertIn("suite: red in job 1 of 1: test_long.Heir\n", said)

    def test_a_red_unit_is_named_as_it_was_dealt_also_for_an_inherited_or_imported_test(self):
        self.assertNotIn("red in job", self.ended()[-1])
        receipts = iter(range(9))
        common = "import unittest\nclass Common(unittest.TestCase):\n    def test_common(self): self.fail('fictional red')\n"
        for label, change, red in (
                ("inherited", {"shared": common}, ["test_long.Heir", "test_long:remaining"]),
                ("imported", {"shared": common, "test_long": LONG.replace("class Heir(Common)", "class Heir(unittest.TestCase)")}, ["test_long:remaining"]),
                ("a subtest and an unexpected success", {
                    "test_other": "import unittest\nclass Other(unittest.TestCase):\n    def test_b(self):\n        with self.subTest(1): self.fail('fictional red')\n",
                    "test_plain": "import unittest\nclass Plain(unittest.TestCase):\n    def test_a(self): pass\n"
                                  "class Odd(unittest.TestCase):\n    @unittest.expectedFailure\n    def test_c(self): pass\n"}, ["test_other", "test_plain"])):
            for receipt in (None, os.path.join(self.dir, f"receipts-{next(receipts)}")):
                with self.subTest(label, receipt=bool(receipt)):
                    self.put(shared="import unittest\nclass Common(unittest.TestCase):\n    def test_common(self): pass\n", test_long=LONG)
                    self.put(**change)
                    code, said = self.run_job(workers=2, receipts=receipt)
                    named = re.findall(r"(?m)^suite: red in job 1 of 1: (.*)$", said)
                    self.assertEqual((code, sorted(named)), (1, red), said)  # a line each, and each once


class Seconds(Tree):
    def test_seconds_per_test_are_printed_apart_from_the_set_up_of_their_class(self):
        self.put(test_long="""
            import time, unittest
            class Slow(unittest.TestCase):
                @classmethod
                def setUpClass(cls): time.sleep(0.4); print("FICTIONAL_OUTPUT")
                def test_one(self): time.sleep(0.2)
                def test_two(self): pass
        """)
        self.weights(test_long=1)
        for receipts in (None, os.path.join(self.dir, "receipts")):
            with self.subTest(receipts=receipts):
                code, said = self.run_job(workers=1, receipts=receipts)
                self.assertEqual(code, 0)
                line = re.search(rf"(?m)^{suite.TEST_MARK}\ttest_long\tSlow\t([\d.]+)\ttest_one=([\d.]+) test_two=([\d.]+)$", said)
                self.assertTrue(line, said)
                before, one, two = map(float, line.groups())
                self.assertGreaterEqual(before, 0.39); self.assertGreaterEqual(one, 0.19); self.assertLess(two, 0.15)
                if receipts:
                    self.assertNotIn("FICTIONAL_OUTPUT", said + Path(receipts, "worker-1.jsonl").read_text())

    def test_a_class_that_replaces_the_clock_is_green_and_every_second_is_the_real_one(self):
        """The class leaves its clock behind, so what is measured after it, in it and around the next module is held as well."""
        for label, fake in (("a clock that stands at 0", "lambda: 0.0"), ("a mock object", "mock.MagicMock()")):
            self.put(test_long=f"""
                import time, unittest
                from unittest import mock
                class Slow(unittest.TestCase):
                    @classmethod
                    def setUpClass(cls): time.monotonic = {fake}
                    def test_one(self): time.sleep(0.2)
            """, test_plain="import time, unittest\nclass Plain(unittest.TestCase):\n    def test_a(self): time.sleep(0.2)\n")
            self.weights(test_long=3, test_plain=2, test_other=1)
            for receipts in (None, os.path.join(self.dir, "receipts " + label)):
                with self.subTest(label, receipts=bool(receipts)):
                    began = time.monotonic()
                    code, said = self.run_job(workers=1, receipts=receipts)
                    whole = time.monotonic() - began
                    self.assertEqual(code, 0, said)
                    self.assertIn(": 3 modules: test_long test_plain test_other\n", said)
                    self.assertRegex(said, r"(?m)^ROAD-SUITE job=1/1 .* tests=3 .* ok$")
                    units = {unit: float(s) for unit, s in re.findall(rf"(?m)^{suite.MARK}\t(\S+)\t(\S+)\t1$", said)}
                    tests = {cls: (float(before), float(own)) for cls, before, own in
                             re.findall(rf"(?m)^{suite.TEST_MARK}\t\S+\t(\S+)\t(\S+)\ttest_\w+=(\S+)$", said)}
                    self.assertEqual((set(units), set(tests)), ({"test_long", "test_plain", "test_other"}, {"Slow", "Plain", "Other"}), said)
                    for seconds in (*units.values(), *(s for pair in tests.values() for s in pair)):
                        self.assertGreaterEqual(seconds, 0); self.assertLess(seconds, whole + 0.1)
                    for seconds in (units["test_long"], units["test_plain"], tests["Slow"][1], tests["Plain"][1]):
                        self.assertGreaterEqual(seconds, 0.19)

    def test_a_crash_keeps_the_seconds_of_the_tests_that_ended(self):
        code, said = self.run_job(workers=1, CRASH="test_two")
        self.assertEqual(code, 1)
        self.assertRegex(said, rf"(?m)^{suite.TEST_MARK}\ttest_long\tSlow\t[\d.]+\ttest_one=[\d.]+$")

    def weigh(self, *lines, **options):
        log = Path(self.dir, "job.log")
        log.write_text("".join(f"2026-12-25T00:00:00Z {suite.MARK}\t{line}\n" for line in lines), encoding="utf-8")
        with contextlib.redirect_stdout(io.StringIO()):
            suite.cmd_weights(None, [str(log)], **options)
        return suite.read_weights(), Path(suite.WEIGHTS).read_text(encoding="utf-8")

    def test_measured_units_replace_their_seconds_and_together_their_modules(self):
        weights, _ = self.weigh("test_long.Heir\t10.0\t2", "test_long.Gone\t7.0\t1")
        self.assertEqual((weights["test_long.Heir"], weights["test_long"]), (10.0, 100.0))
        self.assertNotIn("test_long.Gone", weights)  # a measurement declares nothing
        weights, _ = self.weigh("test_long.Heir\t10.0\t2", "test_long.Slow.test_one\t11.0\t1",
                                "test_long.Slow.test_two\t12.0\t1", "test_long:remaining\t13.0\t5")
        self.assertEqual((weights["test_long:remaining"], weights["test_long"]), (13.0, 46.0))

    def test_a_unit_that_did_not_finish_is_named_and_gives_no_number(self):
        group, splits = ["test_plain", "test_long.Slow", "test_other"], {"test_long": ["Slow"]}
        for how in ("CRASH", "STOP"):  # the process ends in it, or a test of it stops the run
            with self.subTest(how):
                self.setUp()
                with patch.dict(os.environ, {how: "test_two"}):
                    _code, _ran, per, _kept = suite.run_group(self.tree, group, echo=None, splits=splits)
                self.assertEqual({unit: tests for unit, (_s, tests) in per.items()}, {"test_plain": 1})
                _code, said = self.run_job(workers=1, **{how: "test_two"})  # whole modules, test_long first
                self.assertIn("suite: job 1 of 1 did not finish: test_long test_plain test_other\n", said)
                self.assertNotIn(suite.MARK, said)
                weights, _ = self.weigh(*[line for line in said.splitlines() if suite.MARK in line])
                self.assertEqual((weights["test_long"], weights["test_other"]), (100.0, 5.0))

    def test_a_split_is_declared_with_computed_seconds_and_the_file_says_so_until_a_run_measures_them(self):
        self.weights(test_long=100, test_plain=9)
        weights, text = self.weigh(split=["test_long.Heir=60", "test_long.Slow=30"])
        self.assertEqual({k: v for k, v in weights.items() if k.startswith("test_long")},
                         {"test_long": 100.0, "test_long.Heir": 60.0, "test_long.Slow": 30.0, "test_long:remaining": 10.0})
        self.assertIn(suite.COMPUTED + "test_long.Heir test_long.Slow test_long:remaining\n", text)
        _, again = self.weigh()
        self.assertEqual(again, text)
        _, text = self.weigh("test_long.Slow\t31.0\t2")
        self.assertIn(suite.COMPUTED + "test_long.Heir test_long:remaining\n", text)
        weights, _ = self.weigh(split=["test_long.Heir=6", "test_long.Slow=3", "test_long:remaining=2"])
        self.assertEqual((weights["test_long"], weights["test_long:remaining"]), (100.0, 2.0))  # faster since it was measured
        weights, text = self.weigh(whole=["test_long"])
        self.assertEqual(weights, {"test_long": 100.0, "test_plain": 9.0})
        self.assertNotIn(suite.COMPUTED, text)
        self.assertRaises(SystemExit, self.weigh, split=["test_long.Heir"])
        self.assertRaises(SystemExit, self.weigh, split=["test_long=5"])

    def test_one_call_ends_or_renames_one_part_and_names_no_other(self):
        rows = {"test_long": 100.0, "test_long.Heir": 20.0, "test_long.Slow.test_one": 30.0, "test_long:remaining": 50.0}
        def call(*words):
            self.weights(**rows)
            with contextlib.redirect_stdout(io.StringIO()):
                self.assertEqual(suite.main(["weights", *words]), 0)
            return suite.read_weights(), Path(suite.WEIGHTS).read_text(encoding="utf-8")
        weights, text = call("--whole", "test_long.Heir")
        self.assertEqual(weights, {"test_long": 100.0, "test_long.Slow.test_one": 30.0, "test_long:remaining": 70.0})
        self.assertIn(suite.COMPUTED + "test_long:remaining\n", text)
        self.assertEqual(call("--whole", "test_long.Heir", "--whole", "test_long.Slow.test_one")[0], {"test_long": 100.0})
        self.assertEqual(call("--whole", "test_long.Heir", "--split", "test_long.Slow.test_two=9", "--split", "test_long:remaining=8")[0],
                         {"test_long": 100.0, "test_long.Slow.test_one": 30.0, "test_long.Slow.test_two": 9.0, "test_long:remaining": 8.0})
        weights, text = call("--split", "test_long.Small=30", "--whole", "test_long")  # the old split ends and the new one stands
        self.assertEqual(weights, {"test_long": 100.0, "test_long.Small": 30.0, "test_long:remaining": 70.0})
        self.assertIn(suite.COMPUTED + "test_long.Small test_long:remaining\n", text)
        for name in ("test_long.Hier", "test_long:remaining", "test_plain", "test_long.Slow"):
            with self.assertRaisesRegex(SystemExit, f"NOT WRITTEN: --whole {name}: the file declares no such split or part"):
                call("--whole", name)

        self.put(test_long=LONG.replace("Heir", "Heiress"))  # who renames a part is told the one call that repairs it
        repair = ("--tree", self.tree, "--whole", "test_long.Heir", "--split", "test_long.Heiress=25")
        for stale, words in (("test_long.Heir", repair[:2]), ("test_long.Hieress", (*repair[:4], "--split", "test_long.Hieress=25"))):
            with self.assertRaisesRegex(SystemExit, f"NOT WRITTEN: {stale} does not stand .* --whole {stale} "):
                call(*words)
        self.assertEqual(call(*repair)[0], {"test_long": 100.0, "test_long.Heiress": 25.0, "test_long.Slow.test_one": 30.0,
                                            "test_long:remaining": 45.0})
        self.assertEqual(self.run_job(workers=4)[0], 0)

    def refreshed(self, runs, *options):
        """`weights` with one log per run, each a job that ran test_long in these units -> what it says"""
        logs = []
        for n, seconds in enumerate(runs):
            rows = {("test_long" + u if u.startswith(":") else "test_long." + u): s for u, s in seconds.items()}
            names = list(rows)  # three processes whatever the cut, for a run's shape is no matter of its units
            groups = [names[:-2], names[-2:-1], names[-1:]]
            said = "".join(f"suite: job 1 of 1, process {k} of 3: {len(g)} units: {' '.join(g)}\n" for k, g in enumerate(groups, 1))
            said += "".join(f"{suite.MARK}\t{u}\t{s:.1f}\t1\n" for u, s in rows.items())
            said += f"ROAD-SUITE job=1/1 processes=3 modules=1 tests={len(rows)} seconds=9 exits=0,0,0 ok\n"
            logs.append(os.path.join(self.dir, f"{n}.log"))
            Path(logs[-1]).write_text(said, encoding="utf-8")
        with contextlib.redirect_stdout(io.StringIO()) as out:
            suite.main(["weights", *options, *logs])
        return out.getvalue()

    def cut(self, *parts, seconds=60):
        """The weights file: test_long at these seconds, cut in these parts"""
        rows = {f"test_long.{p}": 5 for p in parts}
        self.weights(**{"test_long": seconds, **rows, "test_long:remaining": seconds - 5 * len(parts)})

    # the runs of the two cuts: as before Slow left the split, and as the file is now
    BEFORE, NOW = {"Heir": 5, "Small": 5, "Slow": 100, ":remaining": 5}, {"Heir": 5, "Small": 5, ":remaining": 105}

    def test_runs_that_were_cut_in_other_units_than_the_file_do_not_make_their_module_cheaper(self):
        equal = {**self.BEFORE, "Slow": 45}  # 60 s in every run: 5 + 5 + 45 + 5
        for label, runs in (("five runs from before", [self.BEFORE] * 5), ("three from before, two from now", [self.BEFORE] * 3 + [self.NOW] * 2),
                            ("nothing grew", [equal] * 4 + [{"Heir": 5, "Small": 5, ":remaining": 50}])):
            with self.subTest(label):  # a line, and neither the module nor its rest takes anything
                self.cut("Heir", "Small")
                self.assertIn("suite: the file does not declare these units of the logs: test_long.Slow: so their modules, and the "
                              "rests of these, keep the seconds they have\n", self.refreshed(runs))
                self.assertEqual(suite.read_weights(), {"test_long": 60.0, "test_long.Heir": 5.0, "test_long.Small": 5.0, "test_long:remaining": 50.0})

    def test_runs_that_dealt_the_module_whole_say_nothing_about_it_or_its_units(self):
        whole = os.path.join(self.dir, "whole.log")
        Path(whole).write_text("suite: job 1 of 1, process 1 of 3: 1 modules: test_long\n" + "".join(
            f"suite: job 1 of 1, process {k} of 3: 1 modules: {m}\n" for k, m in ((2, "test_plain"), (3, "test_other"))) + "".join(
            f"{suite.MARK}\t{m}\t{s}\t1\n" for m, s in (("test_long", 60.0), ("test_plain", 8.0), ("test_other", 4.0))) +
            "ROAD-SUITE job=1/1 processes=3 modules=3 tests=3 seconds=60 exits=0,0,0 ok\n", encoding="utf-8")
        words = "these logs hold runs that dealt whole what the file declares in units: test_long: "
        dear = {"Heir": 5, "Small": 5, ":remaining": 106}  # 116 s where the file says 60
        for runs in ([], [dear] * 5):
            with self.subTest(cut=len(runs)):
                self.cut("Heir", "Small")  # a line, and what the runs that were cut say stands
                self.assertIn(f"suite: {words}these seconds are left out, and without a run that was cut the rows stay as they are\n",
                              self.refreshed(runs, *[whole] * 5))
                rows = suite.read_weights()
                self.assertEqual([rows[u] for u in ("test_long", "test_long:remaining", "test_plain")], [116.0, 106.0, 8.0] if runs else [60.0, 50.0, 8.0])

    def test_runs_that_were_cut_as_the_file_is_now_give_the_module_the_sum_of_its_units(self):
        self.cut("Heir", "Small", seconds=60)
        self.assertNotIn("the units of", self.refreshed([{"Heir": 50, "Small": 40, ":remaining": 30}] * 5))
        self.assertEqual(suite.read_weights()["test_long"], 120.0)

    def test_runs_from_before_a_new_part_are_not_completed_by_more_logs_of_the_same_runs(self):
        for new in (0, 1):  # the file has Slow, and five runs or four of five do not
            runs = [self.NOW] * (5 - new) + [self.BEFORE] * new
            said = f"test_long.Heir 5, test_long.Slow {new}, test_long.Small 5, test_long:remaining 5"
            with self.subTest(new=new):
                self.cut("Heir", "Small", "Slow")
                self.assertIn(f"suite: the units of test_long were not measured equally often: {said}: so test_long keeps the seconds it has\n",
                              self.refreshed(runs))
                self.assertEqual(suite.read_weights()["test_long"], 60.0)

    def test_the_other_reader_of_the_file_takes_the_rows_of_units_and_deals_whole_modules_as_before(self):
        self.weights(test_long=100, test_plain=9, test_other=5)
        modules = ["test_long", "test_new", "test_other", "test_plain"]
        before = statespec_shards.weigh(modules, statespec_shards.read_weights(Path(suite.WEIGHTS)))
        self.weigh(split=["test_long.Heir=60", "test_long.Slow.test_one=30"])
        for path in (suite.WEIGHTS, os.path.join(ROOT, "tools", "suite_weights.tsv")):
            with patch.object(suite, "WEIGHTS", path):
                self.assertEqual(statespec_shards.read_weights(Path(path)), suite.read_weights())  # it refuses with SystemExit
        weights = statespec_shards.read_weights(Path(suite.WEIGHTS))
        self.assertIn("test_long:remaining", weights)
        self.assertEqual(statespec_shards.weigh(modules, weights), before)
        self.assertEqual(sorted(m for shard in statespec_shards.partition(modules, 2, weights) for m in shard), modules)

    def test_what_a_job_prints_is_enough_to_weigh_every_unit_and_a_lost_line_is_said(self):
        for fail_early in (False, True):
            with self.subTest(fail_early=fail_early):
                units = {"test_plain": 9, "test_other": 5, "test_long.Heir": 40, "test_long:remaining": 60}
                self.weights(**{"test_long": 100, **units})
                code, said = self.run_job(workers=2, fail_early=fail_early)
                self.assertEqual(code, 0, said)
                self.assertEqual(sorted(suite.read_logs([self.log(said)])[0]), sorted(units))
                self.assertIn("suite: 3 modules, ", self.refresh(said))
                self.assertLess(suite.read_weights()["test_long"], 100.0)
                for unit, kept in (("test_long.Heir", "test_long.Heir 0, test_long:remaining 1"),
                                   ("test_long:remaining", "test_long.Heir 1, test_long:remaining 0")):
                    self.weights(**{"test_long": 100, **units})
                    self.assertIn(f"the units of test_long were not measured equally often: {kept}: so test_long keeps",
                                  self.refresh(re.sub(rf"(?m)^{suite.MARK}\t{unit}\t.*\n", "", said)))
                    self.assertEqual((suite.read_weights()["test_long"], suite.read_weights()[unit]), (100.0, units[unit]))

    def log(self, text):
        Path(self.dir, "job.log").write_text(text, encoding="utf-8")
        return os.path.join(self.dir, "job.log")

    def refresh(self, text):
        with contextlib.redirect_stdout(io.StringIO()) as out:
            suite.main(["weights", self.log(text)])
        return out.getvalue()


class TheStartOfTheDatabase(Tree):
    """The first module of a process that needs the database pays for its start, and one after a rebuild for that. Neither
    may stand in the seconds of that module; the deal counts the first for every process that has one. The seconds are
    exact: the worker's clock moves only where a fixture sleeps."""
    HELPER = "import time\nBUILDS = []\ndef start_db(seconds): time.sleep(seconds); BUILDS.append(float(seconds))\n"
    USES = ("import time, unittest\nfrom packages.spine.tests import db_util\nclass Uses(unittest.TestCase):\n"
            "    @classmethod\n    def setUpClass(cls): db_util.BUILDS or db_util.start_db(25)\n"
            "    def test_a(self): time.sleep({})\n")

    def setUp(self):
        super().setUp()
        self.enterContext(clocks.stepped_worker())
        self.put(db_util=self.HELPER, test_one=self.USES.format(2), test_two=self.USES.format(3),
                 test_again=self.USES.format("4); db_util.start_db(12"), test_long="import time, unittest\n"
                 "class Long(unittest.TestCase):\n    def test_l(self): time.sleep(40)\n")
        self.rows = {"test_again": 30, "test_two": 20, "test_one": 10, "test_plain": 9, "test_other": 5, "test_long": 1}
        self.own = {"test_one": 2.0, "test_two": 3.0, "test_again": 4.0, "test_long": 40.0, "test_plain": 0.0, "test_other": 0.0}

    def weighed(self, said, **rows):
        """The table that `weights` makes of this output and these rows, and what it says"""
        self.weights(**(rows or self.rows))
        log = Path(self.dir, "job.log")
        log.write_text(said, encoding="utf-8")
        with contextlib.redirect_stdout(io.StringIO()) as out:
            suite.main(["weights", str(log)])
        return suite.read_weights(), out.getvalue()

    def said(self, unit, seconds, *starts):
        return f"{suite.MARK}\t{unit}\t{seconds}\t1\n" + "".join(f"{suite.START_MARK}\t{unit}\t{a}\t{b}\n" for a, b in starts)

    def test_it_is_taken_off_the_unit_that_paid_and_off_no_other_in_any_order(self):
        for how, first in (({}, "test_again"), ({"fail_early": True}, "test_one"), ({"receipts": os.path.join(self.dir, "receipts")}, "test_again")):
            with self.subTest(first=first, **how):
                self.weights(**self.rows)
                code, said = self.run_job(workers=2, **how)
                self.assertEqual(code, 0, said)
                paid = dict(re.findall(rf"(?m)^{suite.START_MARK}\t(\w+)\t(.*)$", said))
                self.assertEqual(paid, {**dict.fromkeys(self.own, "0.0\t0.0"), "test_again": "0.0\t12.0", first: "25.0\t12.0" if first == "test_again" else "25.0\t0.0"})
                self.assertEqual(self.weighed(said)[0], {**self.own, "db_util": 25.0})
                self.assertEqual(dict(re.findall(r"(?m)^ROAD-SECONDS\t(\w+)\t([\d.]+)", said))[first], "41.0" if first == "test_again" else "27.0")

    def test_the_row_is_the_median_of_the_first_starts_and_only_they(self):
        said = "".join(self.said("test_one", 2 + first, (first, again)) for first, again in ((20.0, 0.0), (30.0, 0.0), (90.0, 0.0), (0.0, 0.0)))
        table, _ = self.weighed(said + self.said("test_again", 16.0, (0.0, 12.0)))
        self.assertEqual((table["db_util"], table["test_one"], table["test_again"]), (30.0, 2.0, 4.0))
        text = Path(suite.WEIGHTS).read_text(encoding="utf-8")
        with contextlib.redirect_stdout(io.StringIO()) as out:
            suite.main(["weights", "--tree", self.tree])  # the row is no module of the tree, and stays
        self.assertEqual(Path(suite.WEIGHTS).read_text(encoding="utf-8"), text)
        self.assertIn("suite: 6 modules, ", out.getvalue())
        self.assertEqual(statespec_shards.read_weights(Path(suite.WEIGHTS)), suite.read_weights())

    def test_a_log_that_does_not_say_it_is_never_mixed_with_one_that_does(self):
        old, new = self.said("test_one", 27.0), self.said("test_one", 27.0, (25.0, 0.0))
        table, said = self.weighed(old)
        self.assertEqual((table["test_one"], "db_util" in table), (27.0, False))  # as before
        self.assertIn("suite: these logs do not say what the start of the database cost: it stays in the seconds of the unit that paid it\n", said)
        for label, logs, rows, own in (("both kinds in one call", old + new + old, self.rows, 2.0), ("the file has the row", old, {**self.rows, "db_util": 24}, 10.0)):
            with self.subTest(label):
                table, said = self.weighed(logs, **rows)
                self.assertEqual(table["test_one"], own)
                self.assertRegex(said, r"suite: [12] of the measurements do not say what the start of the database cost: they are left out")
        self.assertIn("suite: 5 rows are older than the row db_util and may hold a start of the database themselves\n", self.weighed(new)[1])

    def test_a_measurement_that_fails_changes_no_result_and_no_seconds(self):
        for label, keeps in (("no list", "NONE"), ("no numbers", "BUILDS = ['fictional']; NONE"), ("more than the module took", "BUILDS = [500.0]; NONE"),
                             ("less than nothing", "BUILDS = [-1.0]; NONE"), ("no list at all", "BUILDS = 7; NONE")):
            with self.subTest(label):
                self.put(db_util=f"import time\n{keeps} = []\ndef start_db(seconds): time.sleep(seconds); NONE.append(seconds)\n",
                         test_one=self.USES.replace("db_util.BUILDS or ", "").format(2), test_two=self.USES.replace("db_util.BUILDS or ", "").format(3), test_again=self.USES.replace("db_util.BUILDS or ", "").format(4))
                self.weights(**self.rows)
                code, said = self.run_job(workers=2)
                self.assertEqual(code, 0, said)
                self.assertEqual(dict(re.findall(r"(?m)^ROAD-SECONDS\t(\w+)\t([\d.]+)", said)),
                                 {"test_one": "27.0", "test_two": "28.0", "test_again": "29.0", "test_long": "40.0", "test_plain": "0.0", "test_other": "0.0"})
                self.assertNotIn(f"{suite.START_MARK}\ttest_again", said)  # the first of its process

    def test_the_deal_counts_a_start_for_every_process_that_has_a_database(self):
        needs, lean = [f"test_d{k}" for k in range(6)], [f"test_l{k}" for k in range(4)]
        rows = dict.fromkeys(needs + lean, 10.0)
        def processes(**more):
            groups = suite.job_groups(needs + lean, {**rows, **more}, 1, 1, 4, set(lean))
            self.assertEqual(sorted(m for g in groups for m in g), needs + lean)
            return sorted(len(g) for g in groups if g[0] in lean)
        self.assertEqual(processes(), [2, 2])            # 30 and 20 s; one process for them would take 40
        self.assertEqual(processes(db_util=20.0), [4])   # 20 + 20 and 40 s; two for them would leave 20 + 30

    def test_a_long_module_without_a_row_is_named_and_not_one_that_only_paid_for_the_start(self):
        self.put(test_one=self.USES.format(29))
        self.weights(test_plain=9)
        for workers in (1, 2):
            code, said = self.run_job(workers=workers)
            self.assertEqual(code, 0)
            self.assertRegex(said, r"(?m)^ROAD-SECONDS\ttest_(one|two|again)\t(5[24]|4[01]|28)\.0")  # one of them paid
            self.assertEqual(re.findall(r"(?m)^suite: no row: .*$", said), ["suite: no row: test_long 40"])
        self.weights(test_plain=9, test_long=1)
        self.assertNotIn("no row", self.run_job()[1])


class TheRealTree(unittest.TestCase):
    def test_every_declared_split_holds_and_the_units_are_the_suites_own_discovery(self):
        modules = suite.discover(ROOT)
        weights, _gone = suite.fitting(ROOT, suite.read_weights())  # as `run` deals: a renamed test is no fault of the tree
        splits, lean = suite.declared(weights), set(suite.no_database(ROOT, modules))
        self.assertTrue(splits)
        self.assertEqual(sorted(set(splits) - set(modules)), [], "a split of a module the tree no longer has")
        whole = listed(ROOT, sorted(splits))
        units = [u for m in sorted(splits) for u in suite.units([m], weights, 10**6)]
        held = listed(ROOT, units, splits)
        for module in sorted(splits):
            mine = [i for u in units if suite.unit_module(u) == module for i in held[u]]
            self.assertEqual(collections.Counter(mine), collections.Counter(whole[module]), module)
        for unit in units:
            self.assertIn(unit, weights, "a unit without seconds")
        self.assertEqual(suite.split_faults(ROOT, weights), [])
        for n, workers in ((24, 2), (16, 2), (16, 4), (12, 4), (8, 4), (20, 4), (24, 3), (32, 2), (1, 1)):
            groups = [g for k in range(1, n + 1) for g in suite.job_groups(modules, weights, k, n, workers, lean)]
            dealt = collections.defaultdict(list)
            for unit in (u for g in groups for u in g):
                dealt[suite.unit_module(unit)].append(unit)
            self.assertEqual(sorted(dealt), modules)
            for module, held in dealt.items():  # whole, or each part once and the rest
                self.assertIn(sorted(held), ([module], sorted(suite.units([module], weights, 10**6))), (n, workers))
            self.assertTrue(all(len({suite.unit_module(u) for u in g}) == len(g) for g in groups))


if __name__ == "__main__":
    unittest.main()
