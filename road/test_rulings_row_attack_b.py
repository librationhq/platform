#!/usr/bin/env python3
"""road/test_rulings_row_attack_b.py: reviewer B's attack on the change that makes `PRODUCT_RULINGS.md` the founder's
alone in the path map (his answer 20 of 1 December 2026), line B (the generated file and the landing; what read the old
class).

The change moves the file from WALL-WORDS (the suite and an approver's status) to WALL-LAW (the founder alone), so the
suite is no longer run for a change to it: not on the pull request, not on main after the merge. Its description says
that loses nothing ("So the suite's verdict did not depend on these bytes"; to the founder: "No test or program reads
the rulings file today, so the suite never depended on it"), and on that premise calls the law's wall 8 still true
("their tests run on every change that can alter them"). Counted over the whole population it is false: a FLOOR test
that only the suite runs (it reaches a database, so the fast checks leave it out) walks EVERY file of the tree, the
rulings file included, and fails on a retired sentence in any of them. A rulings change that carries one was refused by
`checks` on main's map; on the head's map `checks` passes without running it, the push to main runs no suite either,
and main turns red at the next change that does, with a cure that needs the founder's own approval (the file is his).

No network, no database: the FLOOR test's own walk (its source, read from the tree, run unmodified) is driven over a
fictional tree in a temporary folder. This file never holds a retired sentence: it reads them from that test.
    python3 road/test_rulings_row_attack_b.py"""
import ast, os, pathlib, sys, tempfile, unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import decide, suite, tier  # noqa: E402

M = tier.load_map()
CORPUS = "packages/spine/tests/test_corpus.py"
WALK = "test_the_STALE_REFUSAL_IS_GONE_FROM_THE_WHOLE_TREE"


def the_walk():
    """The FLOOR test's whole-tree walk as the tree holds it: -> (the module's source, the walk's function alone as a
    module, the retired sentences of its own `stale` tuple)."""
    with open(os.path.join(ROOT, CORPUS), encoding="utf-8") as fh:
        source = fh.read()
    fn = next(n for n in ast.walk(ast.parse(source)) if isinstance(n, ast.FunctionDef) and n.name == WALK)
    stale = next(ast.literal_eval(n.value) for n in ast.walk(fn)
                 if isinstance(n, ast.Assign) and [getattr(t, "id", None) for t in n.targets] == ["stale"])
    return source, ast.Module(body=[fn], type_ignores=[]), stale


def run_walk(module, root, source):
    """The walk, with its `__file__` in a fictional tree at `root` (whose test_corpus.py is the tree's own, so its two
    declarations stand where they stand). -> None, or the AssertionError it raised."""
    here = pathlib.Path(root, CORPUS)
    here.parent.mkdir(parents=True, exist_ok=True)
    here.write_text(source, encoding="utf-8")
    scope = {"pathlib": pathlib, "__file__": str(here)}
    exec(compile(module, CORPUS, "exec"), scope)
    try:
        scope[WALK](unittest.TestCase())
    except AssertionError as e:
        return e
    return None


class TheRulingsFileStillDecidesASuiteTest(unittest.TestCase):
    def test_a_rulings_change_that_turns_a_floor_test_red_is_run_through_the_suite_before_it_lands(self):
        # 1. A FLOOR test (a product promise's) that reaches a database: only the suite runs it.
        self.assertEqual(tier.classify(CORPUS, M)[0], "FLOOR")
        self.assertIn("test_corpus", suite.discover(ROOT))
        self.assertNotIn("test_corpus", suite.no_database(ROOT))
        # 2. Its walk reads the rulings file: over a fictional tree it passes; with one retired sentence appended to the
        # rulings file (a fictional ruling) it fails, and names that file.
        source, module, stale = the_walk()
        self.assertTrue(stale)
        with tempfile.TemporaryDirectory() as root:
            for i in range(320):
                note = pathlib.Path(root, "docs", f"note-{i}.md")
                note.parent.mkdir(parents=True, exist_ok=True)
                note.write_text(f"a fictional note {i}\n", encoding="utf-8")
            rulings = pathlib.Path(root, "PRODUCT_RULINGS.md")
            rulings.write_text("Ruling 1 of a fictional sitting, word for word.\n", encoding="utf-8")
            self.assertIsNone(run_walk(module, root, source))
            rulings.write_text(rulings.read_text(encoding="utf-8") + f"Ruling 2 names the {stale[0]}.\n", encoding="utf-8")
            failed = run_walk(module, root, source)
            self.assertIsNotNone(failed)
            self.assertIn("'PRODUCT_RULINGS.md'", str(failed))
        # 3. So a change to the rulings file can turn that FLOOR test red: `checks` must run the suite for it, on the
        # pull request and on main after the merge (main's map did), and the founder is asked for it (as the change wants).
        flags = tier.compute([("M", "PRODUCT_RULINGS.md")], M, None, tier.read_tests(ROOT, M))["needs"]
        for event in ("pull_request", "push"):
            with self.subTest(event=event):
                self.assertTrue(decide.plan(event, "NO-QUEUE", flags)["suite"],
                                f"checks.yml under {event}: no suite for a change to PRODUCT_RULINGS.md, though {CORPUS} "
                                "(FLOOR; only the suite runs it) reads that file and fails on it")
        self.assertTrue(flags["founder"])


if __name__ == "__main__":
    unittest.main()
