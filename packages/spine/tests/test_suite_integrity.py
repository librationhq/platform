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

#: **`test*.py`, NOT `test_*.py`** — a door caught the one-character
#: gap: `unittest discover`'s DEFAULT pattern is `test*.py`, so a
#: `testfoo.py` would be RUN by the suite and never SCANNED by this
#: guard. Matching discover's own pattern is the only way this file
#: sees exactly what the suite sees; anything narrower is a guard
#: with a blind spot shaped like a missing underscore.
_SUITE_GLOB = "test*.py"


class SuiteIntegrityTest(unittest.TestCase):
    def test_every_DEFINED_test_is_actually_COLLECTED(self):
        loader = unittest.TestLoader()
        mismatches = []
        for path in sorted(TESTS.glob(_SUITE_GLOB)):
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

    def test_NO_test_METHOD_is_DEFINED_TWICE(self):
        """**THE AXIS THE SET CONVERSION DROPPED — and it needs its own
        method, which I learned by measuring.**

        The first version of the collection guard compared
        `len(defined)` to `countTestCases()`. I widened it to a set
        difference to defeat a balancing attack (an orphan plus one
        dynamically-attached method made the totals agree), and in doing
        so stopped catching the purest instance of what this file exists
        for: two `def test_alpha` in one class — copy-pasted, never
        renamed — where the FIRST is silently shadowed and never runs.
        Count check: 3 defined vs 2 collected, RED. Set difference:
        `{alpha,beta} - {alpha,beta}` = `[]`, GREEN. Measured live on
        this file: a shadowing copy of
        `test_every_DEFINED_test_is_actually_COLLECTED` passed at exit 0,
        "Ran 2 tests OK", with the real one never running.

        **THE COMMIT THAT DID THAT CARRIED, IN ITS OWN MESSAGE, THE
        LESSON "a cure that replaces a check instead of adding to it is
        the same defect wearing the cure's clothes."** I wrote it about
        the card lease and committed it here, one file over, in the same
        commit. "A set difference cannot be BALANCED" was true;
        "strictly stronger" was not.

        **AND IT LIVES IN ITS OWN METHOD BECAUSE MY FIRST CURE PUT IT
        INSIDE THE ONE THE SHADOW REPLACES.** A duplicate detector nested
        in `test_every_DEFINED_test_is_actually_COLLECTED` cannot fire
        when that method is itself the thing being shadowed — measured,
        SURVIVED 0/2. Split apart, shadowing either one leaves the other
        running to catch the duplicate that the shadow created.

        **THE RESIDUAL CEILING, STATED RATHER THAN IMPLIED:** shadowing
        THIS method specifically still escapes, because the check that
        would catch it is the one being replaced. No arrangement of
        methods inside one file removes that — it is a fixed point, not
        an oversight. What the split buys is that an ACCIDENT (the
        copy-paste this exists for) is always caught, and only a
        deliberate, targeted shadow of this exact name is not.
        """
        offenders = []
        for path in sorted(TESTS.glob(_SUITE_GLOB)):
            found = _DEF.findall(path.read_text())
            dupes = sorted({n for n in found if found.count(n) > 1})
            if dupes:
                offenders.append(f"{path.name}: DEFINED TWICE: {dupes}")
        self.assertEqual(
            offenders, [],
            "a test method is DEFINED TWICE in one file, so the FIRST is "
            "silently shadowed and never runs — the set-difference guard "
            "cannot see this, because both names are still collected")

    def test_NO_test_is_SKIPPED(self):
        """**v1.20 makes skipping an existing check a campaign P0, and
        nothing was enforcing it.** A door measured the hole: a skipped
        test stays COLLECTED, so the collection guard above passes, and
        the suite exits 0 with `OK (skipped=1)` — a test that has stopped
        asserting anything, reported as health. It is louder than a
        shadowed duplicate (the runner prints it), but "louder" is not
        "caught", and nobody reads a green run's stdout.

        **THIS ASKS THE OBJECT, NOT THE SOURCE.** My first version
        grepped for the decorator's spelling and immediately flagged
        ITSELF — its own detector string matched — which is this file's
        own recurring defect in miniature: a guard measuring the shape of
        its own question. `unittest` sets `__unittest_skip__` on whatever
        it will refuse to run, from `@skip`, `@skipIf`, `@skipUnless`, at
        method OR class level, however spelled and however imported. That
        attribute IS the property; a regex over source is a proxy for it.

        **WHAT THIS CANNOT DO, said so nobody reads it as more:** a
        runtime `self.skipTest(...)` inside a test body is invisible here
        — it is a decision made while running, not a property of the
        collected object. That form shows up in the runner's own skip
        count, which this cannot see without executing the suite.

        This enforces a law that already exists rather than inventing
        one. **If a skip is ever genuinely right, that is a founder
        decision** — a recorded amendment, not a decorator — and this
        test failing is what forces the question into the open instead of
        leaving it in a diff.
        """
        loader = unittest.TestLoader()
        skipped = []
        for path in sorted(TESTS.glob(_SUITE_GLOB)):
            for case in _collected(loader,
                                   f"packages.spine.tests.{path.stem}"):
                method = getattr(case, case._testMethodName, None)
                if (getattr(case.__class__, "__unittest_skip__", False)
                        or getattr(method, "__unittest_skip__", False)):
                    skipped.append(case.id())
        self.assertEqual(
            sorted(skipped), [],
            "a test is SKIPPED. Under v1.20 that is a campaign P0 unless "
            "the founder has recorded the amendment: a skipped check "
            "reports the same silence as one that never existed, while "
            "the suite still exits 0")

    def test_this_guard_can_actually_SEE_the_suite(self):
        """The reachability half. A glob that matched nothing, or a
        regex that matched nothing, would make the check above pass over
        an empty world — which is how a guard becomes decorative."""
        files = list(TESTS.glob(_SUITE_GLOB))
        self.assertGreater(len(files), 10,
                           "the suite glob found almost nothing")
        total = sum(len(_DEF.findall(p.read_text())) for p in files)
        self.assertGreater(total, 100,
                           "the method regex stopped matching this repo's "
                           "style, so the count check above is vacuous")


def _collected(loader, module):
    """Every TestCase instance the loader actually produces — the
    OBJECTS, so a caller can ask them about themselves rather than
    asking their source text how it is spelled."""
    cases, stack = [], [loader.loadTestsFromName(module)]
    while stack:
        item = stack.pop()
        if isinstance(item, unittest.TestSuite):
            stack.extend(item)
        else:
            cases.append(item)
    return cases


def _collected_names(loader, module):
    return {c.id().rsplit(".", 1)[-1] for c in _collected(loader, module)}


if __name__ == "__main__":
    unittest.main()
