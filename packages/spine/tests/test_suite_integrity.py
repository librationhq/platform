# THE SUITE MUST RUN EVERY TEST IT DEFINES.
#
# **A witness that is never collected reports exactly what a witness that
# caught everything reports: silence.** On 2026-08-03 I appended a new
# API test with `cat >>`, so it landed AFTER `if __name__ == "__main__":`
# — indented into that block instead of onto the class. `unittest`
# collected 334 while 335 were defined, and "Ran 17 tests / OK" read like
# the new one passing.
#
# It compounded: the sabotage written to prove that test discriminates
# invoked it by full dotted name. That ERRORS when the method does not
# exist — returncode != 0 — which the harness scored as CAUGHT 2/2. Two
# measurements, both empty, both reading as success.
#
# The count is the one thing that cannot be fooled by any of that, and
# nothing was checking it. Now something is.
#
# WHAT THIS CANNOT DO, said so nobody reads it as more: it proves every
# defined method is COLLECTED, never that any of them asserts anything
# real. A test that runs and checks nothing passes here exactly as a good
# one does — the same "necessary layer, never sufficient" shape the
# accessibility floor and the fictional register both carry.
import pathlib
import re
import unittest

TESTS = pathlib.Path(__file__).resolve().parent

#: This file's own methods are counted like any other's — it is not
#: exempt from the rule it enforces.
_DEF = re.compile(r"^    def (test_\w+)", re.M)


class SuiteIntegrityTest(unittest.TestCase):
    def test_every_DEFINED_test_is_actually_COLLECTED(self):
        loader = unittest.TestLoader()
        mismatches = []
        for path in sorted(TESTS.glob("test_*.py")):
            defined = set(_DEF.findall(path.read_text()))
            module = f"packages.spine.tests.{path.stem}"
            # **NAMES, NOT COUNTS.** The first version compared
            # `len(defined)` to `countTestCases()`, and a door defeated
            # it with one balancing addition: an orphan under
            # `if __name__ == "__main__":` PLUS one dynamically-attached
            # method made the totals agree, and it survived 0/2. The
            # commit had claimed "the count is the one thing none of that
            # can fool" — false by exactly one line. A set difference
            # cannot be balanced.
            orphans = sorted(defined - _collected_names(loader, module))
            if orphans:
                mismatches.append(
                    f"{path.name}: defined but NEVER COLLECTED: {orphans}")
        self.assertEqual(
            mismatches, [],
            "a test method is DEFINED and never COLLECTED. The usual cause "
            "is indentation that attached it to `if __name__ == \"__main__\":` "
            "or to a plain function rather than a TestCase — it will report "
            "silence forever, and a sabotage aimed at it will 'catch' by "
            "failing to find it")

    def test_this_guard_can_actually_SEE_the_suite(self):
        """The reachability half. A glob that matched nothing, or a
        regex that matched nothing, would make the check above pass over
        an empty world — which is how a guard becomes decorative."""
        files = list(TESTS.glob("test_*.py"))
        self.assertGreater(len(files), 10,
                           "the suite glob found almost nothing")
        total = sum(len(_DEF.findall(p.read_text())) for p in files)
        self.assertGreater(total, 100,
                           "the method regex stopped matching this repo's "
                           "style, so the count check above is vacuous")


def _collected_names(loader, module):
    names = set()
    stack = [loader.loadTestsFromName(module)]
    while stack:
        item = stack.pop()
        if isinstance(item, unittest.TestSuite):
            stack.extend(item)
        else:
            names.add(item.id().rsplit(".", 1)[-1])
    return names


if __name__ == "__main__":
    unittest.main()
