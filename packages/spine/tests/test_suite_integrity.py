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
# **THIS FILE ASKS A PARSER AND THE LOADER'S OWN OBJECTS. IT USED TO ASK
# A REGEX, AND EVERY HOLE A DOOR FOUND HERE WAS THE REGEX'S.** `^    def
# (test_\w+)` sees a method at exactly four spaces, spelled exactly
# `def`. A door walked straight past it four ways — an eight-space
# shadow under `if True:`, an `async def` shadow, a whole nested
# `TestCase` class whose failing test never ran while the suite printed
# "Ran 9 tests OK", and a `setattr` replacement. Three of those four are
# structure, and `ast` sees structure; the fourth is runtime binding and
# no source analysis will ever see it, which is why it is DISCLOSED
# below rather than half-guarded.
#
# WHAT THIS CANNOT DO, said so nobody reads it as more: it proves every
# defined method is COLLECTED and RUNNABLE, never that any of them
# asserts anything real. A test that runs and checks nothing passes here
# exactly as a good one does — the same "necessary layer, never
# sufficient" shape the accessibility floor and the fictional register
# both carry.
import ast
import pathlib
import unittest

TESTS = pathlib.Path(__file__).resolve().parent

#: **`test*.py`, NOT `test_*.py`** — a door caught the one-character
#: gap: `unittest discover`'s DEFAULT pattern is `test*.py`, so a
#: `testfoo.py` would be RUN by the suite and never SCANNED by this
#: guard. Matching discover's own pattern is the only way this file
#: sees exactly what the suite sees; anything narrower is a guard
#: with a blind spot shaped like a missing underscore.
#:
#: **AND `glob`, NOT `rglob`, WHICH IS THE SAME BLIND SPOT ONE AXIS OVER**
#: (found by the sharded gate's reviewing lens, 2026-08-11, in the runner
#: that shares this pattern — so it is cured in both files, one class not
#: one instance). `discover` RECURSES into any directory holding an
#: `__init__.py`; this does not. A `tests/foo/test_bar.py` would be RUN by
#: the suite and never scanned here. The depth axis is guarded by
#: `test_this_guard_can_actually_SEE_the_suite` REFUSING a subpackage
#: outright rather than by widening to `rglob`: there is none today, and a
#: loud stop at the door is honest where dotted-name plumbing for an
#: imaginary shape is not.
_SUITE_GLOB = "test*.py"


class SuiteIntegrityTest(unittest.TestCase):
    def test_every_DEFINED_test_is_actually_COLLECTED(self):
        loader = unittest.TestLoader()
        mismatches = []
        for path in sorted(TESTS.glob(_SUITE_GLOB)):
            # **NAMES, NOT COUNTS.** The first version compared
            # `len(defined)` to `countTestCases()`, and a door defeated
            # it with one balancing addition: an orphan under
            # `if __name__ == "__main__":` PLUS one dynamically-attached
            # method made the totals agree, and it survived 0/2. The
            # commit had claimed "the count is the one thing none of that
            # can fool" — false by exactly one line. A set difference
            # cannot be balanced.
            #
            # The scan is now an AST walk over EVERY `test_*` def at any
            # depth, spelled `def` or `async def`, so the comparison is
            # strictly wider than the regex it replaced.
            defined = {name for _cls, name, _ok in _scan(path)}
            module = f"packages.spine.tests.{path.stem}"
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
        difference to defeat a balancing attack, and in doing so stopped
        catching the purest instance of what this file exists for: two
        `def test_alpha` in one class — copy-pasted, never renamed —
        where the FIRST is silently shadowed and never runs. Count
        check: 3 defined vs 2 collected, RED. Set difference:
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
        INSIDE THE ONE THE SHADOW REPLACES** — measured, SURVIVED 0/2.

        **PER CLASS, because across classes it is not a shadow.** A door
        graded the old file-wide version an OVER-FIRE: two classes in one
        file may both define `test_foo` and BOTH RUN, and the message
        "the FIRST is silently shadowed" is simply false of that shape.
        A guard that cries on a legal arrangement teaches people to edit
        the guard.

        **THE CEILING, CORRECTED AND THEN MEASURED — because the
        previous sentence here was WRONG and a door proved it four
        ways.** It claimed "no arrangement of methods inside one file
        removes that... only a deliberate, targeted shadow of this exact
        name" escapes. False: an eight-space `def` under `if True:`, an
        `async def`, and a nested `TestCase` class all walked past the
        regex this now replaces, and not one of them is this method's
        name. **That was the third consecutive commit in which I stated a
        ceiling smaller than its measured blind spot**, so this one is
        not asserted — it is the output of a harness that tried each
        case twice:

        - plain-`def` self-shadow of THIS method ....... SURVIVES 0/2
        - plain-`def` self-shadow of the unreachable guard . CAUGHT 2/2
        - plain-`def` self-shadow of the skip guard ....... CAUGHT 2/2
        - `async def` self-shadow of THIS method ......... CAUGHT 2/2

        So the fixed point is exactly one cell wide: **a plain `def`
        re-defining this method's own name.** Everything else, including
        the async spelling of the same attack, is caught by a sibling
        guard that is still running. That is what a fixed point should
        look like once it is measured instead of imagined.

        **AND ONE HOLE NO SOURCE ANALYSIS CAN CLOSE**, stated because it
        is real and not because it is comfortable: a runtime rebinding
        (`Klass.test_x = lambda self: None`) leaves the source reading
        correctly and changes only the class dict. `_scan` cannot see it,
        and `test_every_DEFINED_test_is_actually_COLLECTED` will not
        either, because the name is still collected.
        """
        offenders = []
        for path in sorted(TESTS.glob(_SUITE_GLOB)):
            seen: dict[tuple, list[str]] = {}
            for cls, name, _ok in _scan(path):
                seen.setdefault(cls, []).append(name)
            for cls, names in sorted(seen.items()):
                dupes = sorted({n for n in names if names.count(n) > 1})
                if dupes:
                    where = ".".join(cls) if cls else "<module level>"
                    offenders.append(
                        f"{path.name}: {where}: DEFINED TWICE: {dupes}")
        self.assertEqual(
            offenders, [],
            "a test method is DEFINED TWICE in the SAME class, so the FIRST "
            "is silently shadowed and never runs — the set-difference guard "
            "cannot see this, because both names are still collected")

    def test_NO_test_is_STRUCTURALLY_UNREACHABLE(self):
        """**A DEF THE LOADER CAN NEVER REACH, whatever its name.**

        `unittest` collects test methods from TOP-LEVEL `TestCase`
        subclasses. A `test_*` def anywhere else — inside a nested class,
        inside a class defined in a function, or loose under
        `if __name__ == "__main__":` — is dead source that reads exactly
        like live coverage.

        **A door measured the worst shape and it is accident-shaped, not
        adversarial:** a nested `class ...(unittest.TestCase)` whose test
        body was `self.fail(...)`. The suite printed **"Ran 9 tests OK"
        and exited 0**, twice. This file exists because of an indentation
        accident; one paste at the wrong depth does the same thing to a
        whole class at once, and nothing anywhere noticed.

        The collection guard above cannot be relied on for this: it
        compares NAMES, so an unreachable `test_foo` is invisible the
        moment any reachable class also defines `test_foo`. Reachability
        is a different question and gets its own answer.
        """
        stranded = []
        for path in sorted(TESTS.glob(_SUITE_GLOB)):
            for cls, name, reachable in _scan(path):
                if not reachable:
                    where = ".".join(cls) if cls else "<not in any class>"
                    stranded.append(f"{path.name}: {where}.{name}")
                elif name in _async_tests(path):
                    # **AN `async def` TEST IS COLLECTED AND VACUOUS.**
                    # Plain `unittest` calls it, gets a coroutine back,
                    # never awaits it, and counts a pass — a door measured
                    # "Ran 8 tests OK" at exit 0 with `coroutine ... never
                    # awaited` in the log. Reachable, run, and asserting
                    # nothing: the exact silence this file exists for,
                    # wearing a green tick. `IsolatedAsyncioTestCase` is
                    # the real answer if async is ever wanted here; until
                    # something uses it, the honest rule is that this
                    # suite has no runnable async tests.
                    stranded.append(
                        f"{path.name}: {'.'.join(cls)}.{name} is `async "
                        "def` — collected, never awaited, ALWAYS PASSES")
        self.assertEqual(
            sorted(stranded), [],
            "a `test_*` def is STRUCTURALLY UNREACHABLE — nested in another "
            "class, defined inside a function, or loose in a module-level "
            "block. `unittest` collects only from TOP-LEVEL TestCase "
            "subclasses, so this source will never run and its silence "
            "reads exactly like a pass")

    def test_NO_test_is_SKIPPED_or_EXPECTED_to_FAIL(self):
        """**v1.20 makes skipping an existing check a campaign P0, and
        nothing was enforcing it.** A door measured the hole: a skipped
        test stays COLLECTED, so the collection guard passes, and the
        suite exits 0 with `OK (skipped=1)` — a test that has stopped
        asserting anything, reported as health. It is louder than a
        shadowed duplicate (the runner prints it), but "louder" is not
        "caught", and nobody reads a green run's stdout.

        **THIS ASKS THE OBJECT, NOT THE SOURCE.** My first version
        grepped for the decorator's spelling and immediately flagged
        ITSELF — its own detector string matched — which is this file's
        own recurring defect in miniature: a guard measuring the shape of
        its own question. `unittest` sets `__unittest_skip__` on whatever
        it will refuse to run, from `@skip`, `@skipIf`, `@skipUnless`, at
        method OR class level, however spelled and however imported.

        **AND `@expectedFailure` IS THE SAME CLASS, ONE `getattr` AWAY,
        WHICH THE FIRST VERSION MISSED.** A door measured it: a test
        whose body is `self.fail(...)` under `@unittest.expectedFailure`
        runs, FAILS, and the suite prints **"OK (expected failures=1)"
        and exits 0**. That is strictly worse than a skip — the check is
        not merely silent, it is actively failing and being reported as
        health. The guard's own argument ("louder is not caught, and
        nobody reads a green run's stdout") applies verbatim to that line
        of output. Curing the class means walking the sibling, not just
        the member a door happened to name.

        **WHAT THIS CANNOT DO, and the previous version stated this too
        NARROWLY.** It said the invisible case was "a runtime
        `self.skipTest(...)` inside a test body". The principle is right
        — a decision made while running is not a property of a collected
        object — but a door showed the blast radius is far larger than
        one body: **`raise unittest.SkipTest` in `setUpClass` silences
        the WHOLE CLASS**, and the run prints "Ran 0 tests ... OK
        (skipped=1)" at exit 0. Eight checks can vanish on one line. Any
        runtime skip is invisible here; the honest statement names the
        class, not the smallest example of it.

        This enforces a law that already exists rather than inventing
        one. **If a skip is ever genuinely right, that is a founder
        decision** — a recorded amendment, not a decorator.
        """
        loader = unittest.TestLoader()
        muted = []
        for path in sorted(TESTS.glob(_SUITE_GLOB)):
            for case in _collected(loader,
                                   f"packages.spine.tests.{path.stem}"):
                method = getattr(case, case._testMethodName, None)
                for attr, why in (("__unittest_skip__", "SKIPPED"),
                                  ("__unittest_expecting_failure__",
                                   "EXPECTED TO FAIL")):
                    if (getattr(case.__class__, attr, False)
                            or getattr(method, attr, False)):
                        muted.append(f"{case.id()}: {why}")
        self.assertEqual(
            sorted(muted), [],
            "a test is SKIPPED or marked EXPECTED-TO-FAIL. Under v1.20 that "
            "is a campaign P0 unless the founder has recorded the amendment: "
            "either one reports the same silence as a check that never "
            "existed, while the suite still exits 0 — and the expected-"
            "failure form is a check that is ACTIVELY FAILING and being "
            "counted as health")

    def test_every_DB_TOUCHING_TestCase_BUILDS_ITS_OWN_DATABASE(self):
        """**THE PROPERTY THAT MAKES THE SHARD COUNT IRRELEVANT TO STATE —
        and it is guarded here because it is currently TRUE and nothing
        was keeping it so.**

        CI ran the suite as ONE shard on 2026-08-19 (`min(6, cpus - 2)`
        collapses to 1 on a 2-vCPU runner) and went RED where six shards
        were green, which reads as co-location: 93 modules in one process
        on one database. The suite shares fictional endpoints across
        modules — MEASURED, 19 of its 77 `+1555xxxx` numbers are claimed
        by two or three modules each (`+15550177` by `test_confession` and
        `test_channel_suppressions`, `+15550188` by three) — so
        co-location LOOKS like the mechanism.

        **IT IS NOT, AND THIS IS WHY:** every TestCase that touches the
        database calls `start_db()` in its own `setUpClass`, and
        `start_db()` opens with `docker rm -f -v` and re-applies all 88
        migrations. The database is DESTROYED between classes, so no row
        of one module's can ever be seen by another's, in ANY partition.
        A witness on the shared endpoints would therefore go RED on 19
        harmless collisions and buy nothing — a guard firing on a
        non-hazard is as dishonest as one that cannot fire.

        (Dated 2026-11-03, suite-speed, makers 7108 and 7140: the sentence
        above about `docker rm -f -v` describes `start_db()` before that date.
        Within a process it now terminates every client connection, drops
        `postgres` and re-creates it from the process's migrated template, so
        the database is still destroyed between classes. Cluster-wide state
        is fingerprinted and rebuilds the container when it differs; what the
        fingerprint does not see is named in `db_util.py`.)

        This guards the invariant the endpoints are harmless BECAUSE of,
        which is the honest form of "the suite is partition-independent in
        STATE". **It CAN fail:** the day a TestCase reads the database
        without building one, it inherits whatever the previous class
        left — and WHICH class ran previously is decided by the shard
        count. That is the day co-location becomes real and the endpoint
        collisions become live.

        **WHAT IT CANNOT DO,** said plainly rather than left to flatter:
        it proves nothing about state that does NOT live in the database.
        The failure that prompted it was not state at all — it was a
        wall-clock dependence (§5.1's 4.0s `first_progress` budget met by
        a local stub on a host that may deschedule it), and no structural
        guard sees that. Necessary, never sufficient.
        """
        offenders = []
        for path in sorted(TESTS.glob(_SUITE_GLOB)):
            tree = ast.parse(path.read_text(encoding="utf-8"),
                             filename=str(path))
            for node in ast.walk(tree):
                if not isinstance(node, ast.ClassDef):
                    continue
                reads_db = builds_db = False
                for sub in ast.walk(node):
                    if isinstance(sub, ast.Attribute) and sub.attr in (
                            "DSN", "TENANT"):
                        reads_db = True
                    if isinstance(sub, ast.Call):
                        fn = sub.func
                        if isinstance(fn, ast.Attribute):
                            if fn.attr == "start_db":
                                builds_db = True
                            if fn.attr == "connect":
                                reads_db = True
                        elif isinstance(fn, ast.Name) and fn.id == "start_db":
                            builds_db = True
                if reads_db and not builds_db:
                    offenders.append(f"{path.name}::{node.name}")
        self.assertEqual(
            offenders, [],
            "a TestCase reads the database but never calls `start_db()`, so "
            "it runs on whatever database the PREVIOUS class left — and WHICH "
            "class that is depends on the shard count. That makes a green "
            "gate a claim about the partition rather than about the code, and "
            "it makes the suite's shared fictional endpoints (19 of 77 are "
            "claimed by more than one module) a live collision instead of a "
            "harmless one. Give the class its own `start_db()`")

    def test_this_guard_can_actually_SEE_the_suite(self):
        """The reachability half. A glob that matched nothing, or a scan
        that matched nothing, would make every check above pass over an
        empty world — which is how a guard becomes decorative.

        **AND THE DEPTH AXIS, WHICH IS THE SAME QUESTION ASKED DOWNWARD.**
        Every check in this file globs ONE directory. `unittest discover`
        walks INTO any directory carrying an `__init__.py` (3.11 dropped
        namespace-package discovery, so that file is exactly the recursion
        condition), and `evals/statespec_shards.py` — the sharded gate that
        replaces discovery — walks into none. So a `tests/foo/test_bar.py`
        would run under one path, be invisible to the other, and be scanned
        by no guard here. There is no subpackage today (`golden/` holds
        fixtures and carries no `__init__.py`), and the honest cure for a
        blind spot with nothing in it is to make it LOUD, not to widen four
        globs for a shape that does not exist. Whoever adds the first one
        gets this test, by name, telling them what else must learn dotted
        module names first.
        """
        files = list(TESTS.glob(_SUITE_GLOB))
        self.assertGreater(len(files), 10,
                           "the suite glob found almost nothing")
        total = sum(len(_scan(p)) for p in files)
        self.assertGreater(total, 100,
                           "the AST scan stopped finding this repo's tests, "
                           "so every check above is vacuous")
        self.assertEqual(
            sorted(p.parent.name for p in TESTS.glob("*/__init__.py")), [],
            "a test SUBPACKAGE exists under this directory. `unittest "
            "discover` recurses into it; every guard in this file and the "
            "whole of evals/statespec_shards.py do not — so its tests are "
            "unscanned here and missing from the sharded gate, which would "
            "still print GREEN. Teach both to use dotted module names "
            "(rglob + `pkg.sub.mod`) before adding one")

        # **THE SECOND DIVERGENCE AXIS, ONE OVER FROM THE SUBPACKAGE — the
        # CLASS-EDIT the sharded runner's discover() also carries.** A
        # TestCase, or a `load_tests` hook, in the tests package's OWN
        # __init__.py is RUN by `unittest discover` (it imports the start
        # package and honours load_tests) and INVISIBLE to a flat glob. The
        # file is 0 bytes today; the honest cure is the same LOUD STOP, not
        # widening four globs for a hook nobody has written.
        init = TESTS / "__init__.py"
        init_tree = ast.parse(init.read_text()) if init.exists() else ast.parse("")
        nontrivial = _init_runnables(init_tree)
        self.assertEqual(
            nontrivial, [],
            "the tests package's OWN __init__.py is NON-TRIVIAL "
            f"({nontrivial}). `unittest discover` RUNS a TestCase or a "
            "load_tests hook defined there; this guard and the whole of "
            "evals/statespec_shards.py name modules by a flat glob and never "
            "load __init__ as a module — so those tests are unscanned here "
            "and MISSING from the sharded gate, which would still print "
            "GREEN. Move them into a test*.py module before adding one")


def _init_runnables(tree):
    """Names the tests package's `__init__.py` would put in front of the
    loader: a `def load_tests`/`def test_*` (a `class T(TestCase): def test_x`
    among them — the walk descends into the ClassDef), OR a `load_tests` bound
    by ASSIGNMENT rather than `def`.

    **THE ASSIGNMENT FORM — the cheap half of the runtime axis, the
    CLASS-EDIT the sharded runner's `_init_runnables` also carries.** A
    `load_tests = <callable>` (or annotated `load_tests: X = <callable>`)
    binds the SAME package hook a `def load_tests` binds — `unittest discover`
    honours the name however it was bound and RUNS it identically — so a
    def-only walk was a false pass over it. `setattr(cls, "test_x", fn)` and
    `type("D", (TestCase,), {...})` bind a runnable at RUNTIME; no source
    analysis will ever see it — the DISCLOSED ceiling, not a half-guard, the
    same runtime-binding hole `_scan` below discloses. The natural shapes and
    the load_tests assignment are caught; a 0-byte __init__ has none.
    """
    names = []
    for node in ast.walk(tree):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) and (
                node.name == "load_tests" or node.name.startswith("test_")):
            names.append(node.name)
        elif isinstance(node, ast.Assign) and any(
                isinstance(t, ast.Name) and t.id == "load_tests"
                for t in node.targets):
            names.append("load_tests")
        elif isinstance(node, ast.AnnAssign) and isinstance(
                node.target, ast.Name) and node.target.id == "load_tests":
            names.append("load_tests")
    return sorted(names)


# **SIBLING GATE-HYGIENE CENSUS — RESIDUALS NAMED, NOT FIXED (cross-lane).**
# The other source-scan gate-hygiene guard, `_reads_tenant_scoped_set` /
# `_TENANT_FILTER` in packages/spine/tests/test_tenancy_guard.py, carries
# three pre-existing, SAFE-DIRECTION narrowings — each smaller than the raw
# text match it already replaced. Queued for that guard's own owner (this
# pass owns only the __init__ scan above); do NOT widen the census from here:
#   F3 keyed on `.fetchall()` ALONE — a set-reader via `fetchone()`, cursor
#      iteration, or `fetchmany()` is not seen as a census subject.
#   F4 `_TENANT_FILTER` misses atypical tenant filters — `tenant_id = ANY(%s)`
#      and `tenant_id IN (%s)` (neither has the `= %s`/`= %(t)s` shape it
#      keys on).
#   F5 a NON-docstring string literal `tenant_id = %s` plus an unrelated
#      `.fetchall()` mints a false SUBJECT — it over-includes, never hides a
#      leak, so it fails toward MORE scrutiny (the safe direction).


def _scan(path):
    """Every `test_*` def in the file, as `(class_path, name, reachable)`.

    **A PARSER, NOT A REGEX**, because the four escapes a door measured
    were all things a line-anchored pattern cannot express: indentation
    depth, `async def`, and class nesting. `class_path` is the chain of
    enclosing class names (empty for a def outside any class), and a def
    is `reachable` only from a TOP-LEVEL class — which is the only place
    `unittest`'s loader looks.
    """
    found: list[tuple[tuple, str, bool]] = []

    def walk(node, cls_path, in_func):
        for child in ast.iter_child_nodes(node):
            if isinstance(child, ast.ClassDef):
                walk(child, cls_path + (child.name,), in_func)
            elif isinstance(child, (ast.FunctionDef, ast.AsyncFunctionDef)):
                if child.name.startswith("test_"):
                    found.append((cls_path, child.name,
                                  len(cls_path) == 1 and not in_func))
                # Anything defined inside a function is unreachable
                # however it is nested from here down.
                walk(child, cls_path, True)
            else:
                walk(child, cls_path, in_func)

    walk(ast.parse(path.read_text()), (), False)
    return found


def _async_tests(path):
    """`test_*` defs spelled `async def`. Separated from `_scan` so the
    reachability question and the runnability question stay distinct —
    an async test IS reachable; it simply cannot assert anything."""
    names = set()

    def walk(node):
        for child in ast.iter_child_nodes(node):
            if (isinstance(child, ast.AsyncFunctionDef)
                    and child.name.startswith("test_")):
                names.add(child.name)
            walk(child)

    walk(ast.parse(path.read_text()))
    return names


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
